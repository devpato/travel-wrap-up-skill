---
name: travel-wrapped
description: Build a personal "year in travel" wrap-up website from the user's flight confirmation emails. Connects to their mailbox (Gmail, Outlook or whatever email connector they have), finds every plane ticket flown this year, and generates a local, mobile-friendly dashboard with a 3D globe and an animated plane replaying every flight, a full flights table, km/miles flown, money spent on flights, and fun stats (laps around the Earth, % of the way to the Moon, top airline, longest flight, countries visited, CO2 estimate), then opens it in the browser. Use this whenever the user asks for a travel wrap-up, travel wrapped, year in review of their trips or flights, "how much did I fly this year", "how many miles/km did I travel", "how much did I spend on flights", a map or globe of their flights, a flight log or flight history from their email, or a Spotify-Wrapped-style recap of their travel, even if they don't say "dashboard" or "skill".
---

# Travel Wrapped

Turn a year of flight emails into a local website the user can scroll through and show off: a 3D globe with a little plane replaying every flight, the full list of flights, distance flown, and fun stats.

The work splits in two. You do the part that needs judgement (finding and reading the emails, deciding which flights were really flown). A bundled script does the deterministic part (distances, stats, HTML). Keep it that way: don't hand-write the dashboard HTML.

```
scripts/build_dashboard.py   flights JSON in -> index.html out (stdlib only, Python 3.9+)
assets/template.html         the page (globe.gl from a CDN, all data embedded)
assets/airports.tsv          ~185 major airports with coordinates and country
references/email-search.md   search queries, sender domains, parsing tips
examples/sample-flights.json a complete input file, handy as a template
```

## 1. Pick the year and connect to email

- **Year**: the current calendar year, unless the user names another. If it is early January, ask whether they mean the year that just ended.
- **Mailbox**: look at the tools you have for an email connector (names containing `gmail`, `outlook`, `mail`, `exchange`, or a `search_threads` / `search_messages` tool). If there is exactly one, use it. If there are several, ask which inbox(es) to scan; a personal and a work inbox together is common, and flights booked by a travel agent often land in the work one.
- **No email connector?** Tell the user plainly that you need read access to their email, and ask them to connect one (in Claude: Settings > Connectors, then Gmail or Outlook). If a connector-suggestion tool is available (e.g. `suggest_connectors`), call it so they get a one-click card. Offer the fallback too: they can export the relevant emails (`.eml` / `.mbox` / PDFs of e-tickets) into a folder and you read those instead. Don't continue until you have a source.

You only read mail. Never send, label, archive or delete anything in the mailbox while doing this.

## 2. Find the flight emails

Read [references/email-search.md](references/email-search.md) for the query set. The short version:

1. Run several targeted searches limited to the year (airline senders, OTA senders, subject keywords like "itinerary", "e-ticket", "confirmation", "boarding pass"). One broad query misses too much; airlines word things differently.
2. Also search the last ~2 months of the *previous* year: people book in November for a January trip.
3. Page through all results. Collect thread/message IDs first, then open the ones that look like bookings, changes, cancellations or boarding passes.

## 3. Extract flight segments

Read each relevant email and pull out one record per **segment** (a JFK -> LHR -> NBO itinerary is two flights). Use the email's own data; if a field isn't there, leave it out rather than guessing.

Then reconcile, because inboxes are messy:

- **Dedupe**: the same segment shows up in the booking, the check-in reminder, the boarding pass and the receipt. Key on date + flight number + route.
- **Changes**: a schedule change or rebooking supersedes the earlier version of that segment. Keep the latest.
- **Cancellations / refunds**: drop the segment, or mark it `"status": "cancelled"` (the script excludes it from totals and lists it apart).
- **Not flown yet**: flights later this year after today get `"status": "upcoming"`. They show in a "still to come" list and don't count in totals.
- **Someone else's ticket**: if the passenger name on a booking is clearly not the user (they booked for a relative), ask rather than silently including it. If they say "include everyone I booked for", fine.
- **Year boundary**: count a segment by its departure date.

Write the result to a JSON file in the scratchpad (or a temp dir), shaped like this:

```json
{
  "year": 2026,
  "traveler": "Alex",
  "home": "MIA",
  "flights": [
    {
      "date": "2026-03-04",
      "from": "MIA",
      "to": "JFK",
      "airline": "American Airlines",
      "flight": "AA 1234",
      "depart_time": "08:15",
      "arrive_time": "11:20",
      "duration_min": 185,
      "cabin": "Economy",
      "aircraft": "Airbus A321",
      "status": "flown",
      "booking": "b1"
    }
  ],
  "currency": "USD",
  "fx": {"EUR": 1.08},
  "bookings": [
    {"id": "b1", "date": "2026-02-10", "airline": "American Airlines", "total": 412.30, "currency": "USD"},
    {"id": "b2", "date": "2026-03-01", "airline": "American Airlines", "total": 35, "currency": "USD", "kind": "fee", "for": "b1", "label": "Checked bag"},
    {"id": "b3", "date": "2026-04-02", "airline": "Iberia", "total": 86.20, "currency": "EUR", "points": 34000, "program": "Iberia Plus"}
  ],
  "airports": {
    "XYZ": {"name": "Somewhere Intl", "city": "Somewhere", "country": "US", "lat": 12.34, "lon": -56.78}
  }
}
```

Required per flight: `date` (YYYY-MM-DD), `from`, `to` (IATA codes). Everything else is optional and makes the page richer. `traveler` is a first name for the title (take it from the mailbox owner or ask; omit if unsure). `home` is the IATA code they fly from most, if obvious; the script infers it otherwise.

Leave out confirmation codes, ticket numbers and loyalty numbers. The page doesn't need them and the user may share a screenshot of it.

### Money spent

Prices live on bookings, not segments, because a receipt covers a whole itinerary (a round trip is one price for two or more flights). For each receipt add one entry to `bookings` and point each of its segments at it with `"booking": "<id>"`. The script splits a booking's total across its segments by distance, so a long leg carries more of the fare than a short one.

- **`total`**: what the user actually paid, all-in (fare + taxes + carrier fees), in the receipt's currency. Use the "Total" / "Amount charged" line, not the base fare. If they paid for several passengers and the receipt shows only a combined total, ask whether to count the whole thing or just their share.
- **`refunded`**: amount refunded, if a refund email exists. Net spend is `total - refunded`.
- **Extras**: bag, seat, upgrade, Wi-Fi and change fees usually arrive as separate receipts. Add each as a booking with `"kind": "fee"` (or `"upgrade"`), a short `label`, and `"for": "<booking id>"` so it is spread over that trip's flights.
- **Award tickets**: put the cash part (taxes and fees) in `total` and the miles in `points` with the `program` name. Points are shown separately, never converted to money.
- **Currencies**: set top-level `currency` to the user's home currency (from where they live or what most receipts use). For every other currency that appears, add an `fx` rate: how many units of the home currency one unit of that currency is worth, at a typical rate for the year. Say in your report that these are approximate.
- **Card-portal and agency bookings** (Chase, Amex, Expedia, Concur) usually have the price; the airline's own email for the same trip often doesn't. Match them by date and route and keep one booking.
- **No price found**: leave the segment without a `booking`. The page says how many flights have no price rather than pretending the total is complete. Don't estimate fares.
- **Paid by an employer**: if a trip was clearly booked through a corporate tool or billed to a company card, add `"paid_by": "employer"`. It is still counted, but the page shows how much was on the company.

Bookings are optional: with none, the page just leaves the money section out.

## 4. Build and open the dashboard

```bash
python3 <skill-dir>/scripts/build_dashboard.py flights.json --out ~/travel-wrapped/<year> --open
```

- If it exits with code 3 and lists **missing fx rates**, add those currencies to `"fx"` and rerun.
- If it exits with code 2 and lists **unknown airports**, the bundled table doesn't have them. Add each one under `"airports"` in the JSON with name, city, ISO country code, lat and lon (decimal degrees, two decimals is plenty), then rerun. Don't drop the flight.
- It prints a JSON summary (flights, km, miles, countries, warnings). Read the warnings: they flag things like same-day duplicates or a flight with identical from/to, which usually mean an extraction mistake worth fixing.
- `--open` opens the page in the default browser. If that fails (headless machine), give the user the absolute path to `index.html`.

The page loads the globe library and earth textures from a CDN, so it needs internet the first time it's viewed; everything else is embedded in the one file.

## 5. Report back

Keep it short:

- The headline numbers (flights, distance in km and miles, countries, total spent) and one or two fun facts from the summary.
- If money is included: how many flights had no price, and which exchange rates you assumed.
- Anything you excluded and why (cancelled, someone else's ticket, emails you couldn't parse), so they can tell you if you got one wrong.
- Where the file is. It stays on their machine; don't publish it or upload it anywhere unless they ask, since it reveals where they've been and what they spent. The page has a "hide $" button for sharing screenshots without the money.

If they correct something ("I never took the Denver flight", "you missed my trip to Lisbon"), edit the JSON and rerun the script rather than starting over.
