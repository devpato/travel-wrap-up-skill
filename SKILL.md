---
name: travel-wrapped
description: Build a personal "year in travel" wrap-up web page from the user's flight confirmation emails. Connects to their mailbox (Gmail, Outlook or whatever email connector they have), finds every plane ticket flown this year, and produces a single mobile-friendly HTML page with a 3D globe and an animated plane replaying every flight, a full flights table, km/miles flown, money spent on flights, and fun stats (laps around the Earth, % of the way to the Moon, top airline, longest flight, countries visited, CO2 estimate), then opens it in the browser or hands it over to download. Needs no Python or other software on the user's computer. Use this whenever the user asks for a travel wrap-up, travel wrapped, year in review of their trips or flights, "how much did I fly this year", "how many miles/km did I travel", "how much did I spend on flights", a map or globe of their flights, a flight log or flight history from their email, or a Spotify-Wrapped-style recap of their travel, even if they don't say "dashboard" or "skill".
---

# Travel Wrapped

Turn a year of flight emails into one web page the user can scroll through and show off: a 3D globe with a little plane replaying every flight, the full list of flights, distance flown, money spent, and fun stats.

Many people who ask for this are not technical. Don't make them install anything, run commands or edit files: you do all of it, and they end up with a file that opens in their browser.

The work splits in two. You do the part that needs judgement: finding and reading the emails, and deciding which flights were really flown and what they cost. The page does the arithmetic: distances, totals, charts and the globe are calculated in the browser from the trip data you put in it. So you never calculate distances or stats yourself, and you never hand-write the page's HTML.

```
assets/template.html          the whole page; you fill in one line of it (the trip data)
references/email-search.md    search queries, sender domains, tips for reading flights and prices
examples/sample-flights.json  a complete trip-data example, handy as a template
```

## 1. Pick the year and connect to email

- **Year**: the current calendar year, unless the user names another. If it is early January, ask whether they mean the year that just ended.
- **Mailbox**: look at the tools you have for an email connector (names containing `gmail`, `outlook`, `mail`, `exchange`, or a `search_threads` / `search_messages` tool). If there is exactly one, use it. If there are several, ask which inbox(es) to scan; a personal and a work inbox together is common, and flights booked by a travel agent often land in the work one.
- **No email connector?** Tell the user plainly that you need to read their email, and how to allow it in everyday words: in Claude, open **Settings**, then **Connectors**, and connect Gmail or Outlook. If a connector-suggestion tool is available (e.g. `suggest_connectors`), call it so they get a one-click card. Offer the fallback too: they can save the flight emails or e-ticket PDFs into a folder (or attach them here) and you read those instead. Don't continue until you have a source.

You only read mail. Never send, label, archive or delete anything in the mailbox while doing this.

## 2. Find the flight emails

Read [references/email-search.md](references/email-search.md) for the query set. The short version:

1. Run several targeted searches limited to the year (airline senders, travel-site senders, subject keywords like "itinerary", "e-ticket", "confirmation", "boarding pass"). One broad query misses too much; airlines word things differently.
2. Also search the last ~2 months of the *previous* year: people book in November for a January trip.
3. Page through all results. Collect thread/message IDs first, then open the ones that look like bookings, changes, cancellations, receipts or boarding passes.

## 3. Extract flight segments

Read each relevant email and pull out one record per **segment** (a JFK -> LHR -> NBO itinerary is two flights). Use the email's own data; if a field isn't there, leave it out rather than guessing.

Then reconcile, because inboxes are messy:

- **Dedupe**: the same segment shows up in the booking, the check-in reminder, the boarding pass and the receipt. Key on date + flight number + route. (The page also drops exact repeats, but do it yourself so your report is right.)
- **Changes**: a schedule change or rebooking supersedes the earlier version of that segment. Keep the latest.
- **Cancellations / refunds**: drop the segment, or mark it `"status": "cancelled"` (the page leaves it out of the totals).
- **Not flown yet**: flights after today get `"status": "upcoming"`. They show in a "still to come" list and don't count in totals.
- **Someone else's ticket**: if the passenger name on a booking is clearly not the user (they booked for a relative), ask rather than silently including it. If they say "include everyone I booked for", fine.
- **Year boundary**: count a segment by its departure date.

Put it all in one trip-data object shaped like this (the full example is [examples/sample-flights.json](examples/sample-flights.json)):

```json
{
  "year": 2026,
  "generated": "2026-12-15",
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
    "XYZ": {"city": "Somewhere", "country": "US", "lat": 12.34, "lon": -56.78}
  }
}
```

- Required per flight: `date` (YYYY-MM-DD), `from`, `to` (IATA airport codes). Everything else is optional and makes the page richer.
- `generated` is today's date. The page uses it to tell flown flights from upcoming ones, so it stays right when opened later.
- `traveler` is a first name for the title (take it from the mailbox owner or ask; leave it out if unsure). `home` is the airport they fly from most, if obvious; the page works it out otherwise.
- Leave out confirmation codes, ticket numbers and loyalty numbers. The page doesn't need them and the user may share a screenshot of it.

### Money spent

Prices live on bookings, not segments, because a receipt covers a whole itinerary (a round trip is one price for two or more flights). For each receipt add one entry to `bookings` and point each of its segments at it with `"booking": "<id>"`. The page splits a booking's total across its segments by distance, so a long leg carries more of the fare than a short one.

- **`total`**: what the user actually paid, all-in (fare + taxes + carrier fees), in the receipt's currency. Use the "Total" / "Amount charged" line, not the base fare. If they paid for several passengers and the receipt shows only a combined total, ask whether to count the whole thing or just their share.
- **`refunded`**: amount refunded, if a refund email exists. Net spend is `total - refunded`.
- **Extras**: bag, seat, upgrade, Wi-Fi and change fees usually arrive as separate receipts. Add each as a booking with `"kind": "fee"` (or `"upgrade"`), a short `label`, and `"for": "<booking id>"` so it is spread over that trip's flights.
- **Award tickets**: put the cash part (taxes and fees) in `total` and the miles in `points` with the `program` name. Points are shown separately, never converted to money.
- **Currencies**: set top-level `currency` to the user's home currency (from where they live or what most receipts use). For every other currency that appears, add an `fx` rate: how many units of the home currency one unit of that currency is worth, at a typical rate for the year. A currency without a rate is left out of the totals, so don't skip this. Say in your report that the rates are approximate.
- **Card-portal and agency bookings** (Chase, Amex, Expedia, Concur) usually have the price; the airline's own email for the same trip often doesn't. Match them by date and route and keep one booking.
- **No price found**: leave the segment without a `booking`. The page says how many flights have no price rather than pretending the total is complete. Don't estimate fares.
- **Paid by an employer**: if a trip was clearly booked through a corporate tool or billed to a company card, add `"paid_by": "employer"`. It is still counted, but the page shows how much was on the company.

Bookings are optional: with none, the page just leaves the money section out.

### Check airports before building

The page knows about 185 major airports. They are listed in `assets/template.html` under `AIRPORT_LIST`, one per line, starting with the code (e.g. `SFO|San Francisco|US|...`). For every code in the flights that isn't in that list, add an entry under `"airports"` with `city`, `country` (ISO 2-letter code), `lat` and `lon` (decimal degrees; two decimals is plenty). A flight with an unknown airport is left off the page, so do this every time.

## 4. Make the page

The page is the template with one line changed. In `assets/template.html` there is exactly one line:

```js
const RAW = null; // __TRAVEL_DATA__
```

Replace that whole line with the trip data:

```js
const RAW = { "year": 2026, "generated": "2026-12-15", "flights": [ ... ] };
```

Steps:

1. **Copy the template** to the output file, keeping it as an `.html` file:
   - On the user's own computer (e.g. Claude Code): `~/travel-wrapped/<year>/index.html`.
   - In a Claude app with a sandbox: the folder for files you give the user (for example `/mnt/user-data/outputs/`), named `travel-wrapped-<year>.html`.
   Use whatever file tools you have: a shell copy, or a file copy/write tool.
2. **Replace the one line** in the copy with an edit/replace tool, targeting `const RAW = null; // __TRAVEL_DATA__`. Change only that line. The rest of the file is long; rewriting it by hand risks breaking it. If you have no way to edit a file in place, read the template and write it out in full with only that line changed.
3. **Keep the data valid**: it must be a JSON object (double-quoted keys and strings, no trailing commas, no comments). Inside text values, write `</` as `<\/`.

Then get it in front of the user:

- **On their computer**: open it in the default browser (`open <file>` on macOS, `xdg-open <file>` on Linux, `start "" <file>` on Windows). If that fails, give them the full path and tell them to double-click it.
- **In a Claude app**: give them the file to download. Tell them in plain words: download it, then double-click it to open it in their browser (or open it on their phone). Don't publish it to a public link unless they ask.

The page loads the globe and earth images from the internet, so it needs a connection to show the globe; everything else works offline. At the bottom, a "Data notes" section lists anything the page left out (unknown airports, missing exchange rates, duplicates, bookings not linked to a flight).

## 5. Report back

Keep it short, in everyday words, without technical terms:

- How many flights and countries, and the total spent if you have prices. Point them to the page for distances and the rest of the stats; you don't need to work those out.
- If money is included: how many flights had no price, and which exchange rates you assumed.
- Anything you left out and why (cancelled, someone else's ticket, emails you couldn't read), so they can tell you if you got one wrong.
- Where the file is (or that it's ready to download). It stays with them; it shows where they've been and what they spent, so it isn't uploaded anywhere. The page has a "Hide $" button for screenshots without the money.

If they correct something ("I never took the Denver flight", "you missed my trip to Lisbon"), fix the trip data and make the page again the same way, rather than starting over.
