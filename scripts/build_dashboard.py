#!/usr/bin/env python3
"""Build the Travel Wrapped dashboard from a flights JSON file.

Usage:
    python3 build_dashboard.py flights.json --out ~/travel-wrapped/2026 [--open]

Exit codes: 0 ok, 1 bad input, 2 unknown airports (add them under "airports"),
3 missing exchange rates (add them under "fx").
Prints a JSON summary on stdout. Stdlib only, Python 3.9+.
"""
import argparse
import collections
import datetime as dt
import json
import math
import os
import sys
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

EARTH_RADIUS_KM = 6371.0088
EARTH_CIRCUMFERENCE_KM = 40075.0
MOON_DISTANCE_KM = 384400.0
KM_PER_MILE = 1.609344
CRUISE_KMH = 800.0  # average block speed incl. climb/descent
TAXI_HOURS = 0.5

# Rough per-passenger CO2 factors (kg per km), economy. Labelled as an estimate on the page.
CO2_SHORT = 0.15   # < 1500 km
CO2_LONG = 0.11
CABIN_MULT = {"premium economy": 1.5, "premium": 1.5, "business": 2.5, "first": 3.0}


def load_airports():
    table = {}
    with open(os.path.join(ASSETS, "airports.tsv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            iata, city, country, lat, lon = line.split("\t")
            table[iata] = {"city": city, "country": country, "lat": float(lat), "lon": float(lon)}
    return table


def haversine_km(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(h)))


def fail(msg, code=1, **extra):
    print(json.dumps(dict({"ok": False, "error": msg}, **extra), indent=2))
    sys.exit(code)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", required=True, help="output directory (index.html is written there)")
    ap.add_argument("--open", action="store_true", help="open the page in the default browser")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD), for testing")
    args = ap.parse_args()

    with open(os.path.expanduser(args.input), encoding="utf-8") as fh:
        data = json.load(fh)

    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    year = int(data.get("year") or today.year)

    airports = load_airports()
    for code, info in (data.get("airports") or {}).items():
        code = code.strip().upper()
        merged = dict(airports.get(code, {}))
        merged.update(info)
        airports[code] = merged

    raw = data.get("flights") or []
    if not raw:
        fail("no flights in input")

    warnings = []
    seen = set()
    flights, upcoming, cancelled = [], [], []
    missing = set()

    for i, f in enumerate(raw):
        try:
            d = dt.date.fromisoformat(str(f["date"])[:10])
            src = str(f["from"]).strip().upper()
            dst = str(f["to"]).strip().upper()
        except (KeyError, ValueError) as exc:
            fail("flight #%d is missing or has a bad date/from/to: %s" % (i, exc))
        if d.year != year:
            warnings.append("skipped %s %s-%s: departs outside %d" % (d, src, dst, year))
            continue
        if src == dst:
            warnings.append("skipped %s %s-%s: same origin and destination" % (d, src, dst))
            continue
        key = (d.isoformat(), (f.get("flight") or "").replace(" ", "").upper(), src, dst)
        if key in seen:
            warnings.append("dropped duplicate %s %s %s-%s" % (key[0], key[1], src, dst))
            continue
        seen.add(key)
        for code in (src, dst):
            a = airports.get(code)
            if not a or "lat" not in a or "lon" not in a:
                missing.add(code)

        rec = {k: v for k, v in f.items() if k in (
            "airline", "flight", "depart_time", "arrive_time", "duration_min", "cabin", "aircraft", "booking")}
        rec.update({"date": d.isoformat(), "from": src, "to": dst})
        status = (f.get("status") or "").lower()
        if status in ("cancelled", "canceled"):
            cancelled.append(rec)
        elif status == "upcoming" or d > today:
            upcoming.append(rec)
        else:
            flights.append(rec)

    if missing:
        fail("unknown airports: add them under \"airports\" with city, country, lat, lon",
             code=2, missing=sorted(missing))
    if not flights and not upcoming:
        fail("no flights left after filtering", warnings=warnings)

    def enrich(rec):
        a, b = airports[rec["from"]], airports[rec["to"]]
        km = haversine_km(a, b)
        rec["km"] = round(km, 1)
        if rec.get("duration_min"):
            rec["hours"] = round(float(rec["duration_min"]) / 60, 2)
            rec["hours_estimated"] = False
        else:
            rec["hours"] = round(km / CRUISE_KMH + TAXI_HOURS, 2)
            rec["hours_estimated"] = True
        factor = CO2_SHORT if km < 1500 else CO2_LONG
        factor *= CABIN_MULT.get((rec.get("cabin") or "").strip().lower(), 1.0)
        rec["co2_kg"] = round(km * factor, 1)
        rec["international"] = a.get("country") != b.get("country")
        return rec

    flights = sorted((enrich(r) for r in flights), key=lambda r: (r["date"], r.get("depart_time") or ""))
    upcoming = sorted((enrich(r) for r in upcoming), key=lambda r: r["date"])

    # Same-day pairs that are not connections are usually extraction mistakes; flag, don't drop.
    by_day = collections.Counter(r["date"] for r in flights)
    for day, n in by_day.items():
        if n >= 4:
            warnings.append("%d flights on %s: double-check for duplicates" % (n, day))

    stats = compute_stats(flights, airports, data.get("home"), year)
    stats["money"] = compute_money(data, flights, upcoming, cancelled, warnings)

    used = {r["from"] for r in flights + upcoming} | {r["to"] for r in flights + upcoming}
    payload = {
        "year": year,
        "traveler": (data.get("traveler") or "").strip(),
        "generated": today.isoformat(),
        "flights": flights,
        "upcoming": upcoming,
        "cancelled": cancelled,
        "airports": {c: airports[c] for c in sorted(used)},
        "stats": stats,
        "constants": {"earth_km": EARTH_CIRCUMFERENCE_KM, "moon_km": MOON_DISTANCE_KM, "km_per_mile": KM_PER_MILE},
    }

    with open(os.path.join(ASSETS, "template.html"), encoding="utf-8") as fh:
        html = fh.read()
    blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("/*__TRAVEL_DATA__*/null", blob)

    out_dir = os.path.expanduser(args.out)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.abspath(os.path.join(out_dir, "index.html"))
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(html)

    if args.open:
        webbrowser.open("file://" + out)

    print(json.dumps({
        "ok": True,
        "file": out,
        "flights": len(flights),
        "upcoming": len(upcoming),
        "cancelled": len(cancelled),
        "km": stats.get("total_km"),
        "miles": stats.get("total_miles"),
        "countries": stats.get("countries"),
        "fun": stats.get("fun"),
        "money": {k: v for k, v in (stats.get("money") or {}).items()
                  if k in ("currency", "total", "per_flight", "upcoming", "cancelled_lost", "points", "priced_flights", "unpriced_flights")} or None,
        "warnings": warnings,
    }, indent=2, ensure_ascii=False))


def compute_money(data, flights, upcoming, cancelled, warnings):
    """Spread each booking's net cost over its segments by distance; return money stats or None."""
    bookings = [b for b in (data.get("bookings") or []) if b.get("id") is not None]
    if not bookings:
        return None
    base = (data.get("currency") or "USD").strip().upper()
    fx = {str(k).strip().upper(): float(v) for k, v in (data.get("fx") or {}).items()}
    fx[base] = 1.0
    missing = sorted({(b.get("currency") or base).strip().upper() for b in bookings} - set(fx))
    if missing:
        fail("missing fx rates: add them under \"fx\" as units of %s per 1 unit" % base, code=3, missing=missing)

    by_id = {str(b["id"]): b for b in bookings}

    def root(b):
        seen = set()
        while b.get("for") is not None and str(b["for"]) in by_id and str(b["id"]) not in seen:
            seen.add(str(b["id"]))
            b = by_id[str(b["for"])]
        return str(b["id"])

    groups = collections.defaultdict(list)
    for b in bookings:
        groups[root(b)].append(b)

    def net(b):
        cur = (b.get("currency") or base).strip().upper()
        return (float(b.get("total") or 0) - float(b.get("refunded") or 0)) * fx[cur]

    active = flights + upcoming
    for r in active:
        r.pop("cost", None)
    cancelled_lost = unassigned = employer = extras = 0.0
    points = collections.Counter()
    points_upcoming = 0
    for rid, members in groups.items():
        amount = sum(net(b) for b in members)
        segs = [r for r in active if str(r.get("booking")) == rid]
        pts = sum(int(b.get("points") or 0) for b in members)
        if segs:
            total_km = sum(r["km"] for r in segs) or 1.0
            for r in segs:
                r["cost"] = r.get("cost", 0.0) + amount * r["km"] / total_km
                r["cost_split"] = len(segs) > 1
                if pts:
                    r["award"] = True
            flown_share = sum(r["km"] for r in segs if r in flights) / total_km
            if by_id[rid].get("paid_by") == "employer":
                employer += amount * flown_share
            extras += sum(net(b) for b in members if (b.get("kind") or "").lower() in ("fee", "upgrade")) * flown_share
            if pts:
                if flown_share > 0:
                    points[by_id[rid].get("program") or "Points"] += pts
                else:
                    points_upcoming += pts
        elif any(str(r.get("booking")) == rid for r in cancelled):
            cancelled_lost += max(0.0, amount)
        else:
            unassigned += amount
            warnings.append("booking %s (%.2f %s) has no flights linked; not counted" % (rid, amount, base))

    for r in active:
        if "cost" in r:
            r["cost"] = round(r["cost"], 2)
    priced = [r for r in flights if "cost" in r]
    total = sum(r["cost"] for r in priced)
    priced_km = sum(r["km"] for r in priced)
    by_airline = collections.Counter()
    by_month = [0.0] * 12
    for r in priced:
        by_airline[r.get("airline") or "Unknown"] += r["cost"]
        by_month[int(r["date"][5:7]) - 1] += r["cost"]
    paid = [r for r in priced if r["cost"] > 0 and not r.get("award")]  # award cash is only taxes
    return {
        "currency": base,
        "total": round(total, 2),
        "per_flight": round(total / len(priced), 2) if priced else None,
        "per_km": round(total / priced_km, 4) if priced_km else None,
        "upcoming": round(sum(r.get("cost", 0) for r in upcoming), 2),
        "cancelled_lost": round(cancelled_lost, 2),
        "employer": round(employer, 2),
        "extras": round(extras, 2),
        "points": points.most_common(),
        "points_upcoming": points_upcoming,
        "priced_flights": len(priced),
        "unpriced_flights": len(flights) - len(priced),
        "most_expensive": max(priced, key=lambda r: r["cost"]) if priced else None,
        "best_value": min(paid, key=lambda r: r["cost"] / max(r["km"], 1)) if paid else None,
        "by_airline": [(a, round(v, 2)) for a, v in by_airline.most_common()],
        "by_month": [round(v, 2) for v in by_month],
        "fx": {k: v for k, v in fx.items() if k != base},
    }


def compute_stats(flights, airports, home, year):
    if not flights:
        return {"total_km": 0, "total_miles": 0, "countries": [], "fun": []}
    total_km = sum(r["km"] for r in flights)
    visits = collections.Counter()
    for r in flights:
        visits[r["from"]] += 1
        visits[r["to"]] += 1
    home = (home or "").upper() or collections.Counter(r["from"] for r in flights).most_common(1)[0][0]
    home_ap = airports.get(home)

    countries = []
    for r in flights:
        for c in (r["from"], r["to"]):
            cc = airports[c].get("country")
            if cc and cc not in countries:
                countries.append(cc)
    cities = sorted({airports[c].get("city") or c for c in visits})

    airlines = collections.Counter((r.get("airline") or "Unknown") for r in flights)
    routes = collections.Counter(" ⇄ ".join(sorted((r["from"], r["to"]))) for r in flights)
    months = [0] * 12
    months_km = [0.0] * 12
    weekdays = [0] * 7
    for r in flights:
        d = dt.date.fromisoformat(r["date"])
        months[d.month - 1] += 1
        months_km[d.month - 1] += r["km"]
        weekdays[d.weekday()] += 1

    longest = max(flights, key=lambda r: r["km"])
    shortest = min(flights, key=lambda r: r["km"])
    furthest = None
    if home_ap:
        far = max(visits, key=lambda c: haversine_km(home_ap, airports[c]))
        furthest = {"code": far, "km": round(haversine_km(home_ap, airports[far]), 1)}
    extremes = {
        "north": max(visits, key=lambda c: airports[c]["lat"]),
        "south": min(visits, key=lambda c: airports[c]["lat"]),
        "east": max(visits, key=lambda c: airports[c]["lon"]),
        "west": min(visits, key=lambda c: airports[c]["lon"]),
    }
    hours = sum(r["hours"] for r in flights)
    days = sorted({r["date"] for r in flights})
    def is_red_eye(r):
        hh = str(r.get("depart_time") or "").split(":")[0].strip()
        return hh.isdigit() and (int(hh) >= 21 or int(hh) < 5)

    red_eyes = sum(1 for r in flights if is_red_eye(r))

    fun = [
        "%.2f laps around the Earth" % (total_km / EARTH_CIRCUMFERENCE_KM),
        "%.1f%% of the way to the Moon" % (100 * total_km / MOON_DISTANCE_KM),
        "Longest flight: %s → %s (%s km)" % (longest["from"], longest["to"], format(round(longest["km"]), ",")),
    ]
    return {
        "total_km": round(total_km, 1),
        "total_miles": round(total_km / KM_PER_MILE, 1),
        "hours": round(hours, 1),
        "hours_estimated": any(r["hours_estimated"] for r in flights),
        "co2_kg": round(sum(r["co2_kg"] for r in flights)),
        "home": home,
        "countries": countries,
        "cities": cities,
        "airport_visits": visits.most_common(),
        "airlines": airlines.most_common(),
        "top_routes": routes.most_common(5),
        "months": months,
        "months_km": [round(x) for x in months_km],
        "weekdays": weekdays,
        "longest": longest,
        "shortest": shortest,
        "furthest_from_home": furthest,
        "extremes": extremes,
        "international": sum(1 for r in flights if r["international"]),
        "domestic": sum(1 for r in flights if not r["international"]),
        "flight_days": len(days),
        "first": flights[0],
        "last": flights[-1],
        "red_eyes": red_eyes,
        "fun": fun,
    }


if __name__ == "__main__":
    main()
