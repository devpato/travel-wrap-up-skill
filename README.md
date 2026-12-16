# Travel Wrapped ✈️

A Claude skill that turns a year of flight emails into your own "year in travel" recap: a website with a 3D globe and a little plane replaying every flight you took, how far you flew, how much you spent, and a pile of fun stats.

Ask Claude *"make my travel wrapped"* and it reads your inbox, finds every plane ticket from the year, and opens the page in your browser. It works on your phone too.

![Desktop: 3D globe replaying every flight](docs/screenshots/desktop-globe.png)

## What you get

**A 3D globe that replays your year.** A glowing plane flies each trip in order while the camera follows it. Flown routes light up as it goes. You can pause, speed up (1×, 2×, 4×), jump to an overview of every route, or click any flight in the table to replay it.

**The numbers.** Flights, distance (switch between km and miles), hours in the air, countries, airports and airlines.

**Fun facts.** How many times you flew around the Earth, how far you got toward the Moon, your longest and shortest flights, most flown route, the furthest you got from home, your northernmost and southernmost stops, red-eyes, your average flight and a rough CO₂ estimate.

![Stats and fun facts](docs/screenshots/desktop-stats.png)

**Money spent on flights.** Your total, the average per flight, cost per km or mile, extras (bags, seats, upgrades, change fees), miles and points used, how much your employer paid, your priciest flight, your best value flight, and spend by month and by airline. A **Hide $** button takes the money off the page for screenshots.

![Money spent on flights](docs/screenshots/desktop-money.png)

**Every flight in one table.** Date, route, airline and flight number, distance, flight time, cabin and cost. Click a column to sort. Flights booked for later in the year get their own "still to come" list.

![Every flight table](docs/screenshots/desktop-table.png)

**Made for phones too.** The page adapts to small screens: the globe still works with touch, and the table turns into cards.

<p>
  <img src="docs/screenshots/mobile-globe.png" width="250" alt="Mobile: globe">
  <img src="docs/screenshots/mobile-money.png" width="250" alt="Mobile: money spent">
  <img src="docs/screenshots/mobile-table.png" width="250" alt="Mobile: flights as cards">
</p>

*Screenshots use the made-up trips in [`examples/sample-flights.json`](examples/sample-flights.json).*

## Install

### Claude Code

Clone the repo into your personal skills folder so it is available in every project:

```bash
git clone https://github.com/devpato/travel-wrap-up-skill.git ~/.claude/skills/travel-wrapped
```

To make it available in one project only, clone it into that project's `.claude/skills/travel-wrapped` folder instead. Start a new Claude Code session afterwards so it picks the skill up.

### Claude apps (claude.ai, desktop)

Download this repo as a ZIP (green **Code** button, then **Download ZIP**) and upload it as a custom skill in Claude's settings, where you manage skills. The skill needs to run a Python script, so use it where Claude can run code.

### What you need

- **An email connector** for the inbox your flight emails go to: Gmail, Outlook, or any other email connector Claude can use. If none is connected, Claude asks you to add one (in Claude: **Settings > Connectors**). If you'd rather not connect your email, you can export the flight emails to a folder (`.eml`, `.mbox` or PDFs) and point Claude at it.
- **Python 3.9 or newer.** Most Linux systems have it; on macOS it comes with the Xcode Command Line Tools (`xcode-select --install`). The script uses only the standard library, so there's nothing to `pip install`.
- **A web browser with an internet connection** to view the page. The globe library and earth images load from a CDN; everything else is inside the one HTML file.

## Use it

Just ask. Any of these work:

- "Make my travel wrapped for 2026"
- "How many miles did I fly this year, and how much did I spend on flights?"
- "Show me all my flights this year on a globe"
- "Build my travel year in review from my Gmail"

Here is what Claude does:

1. **Connects to your email.** It uses the email connector you have, and asks which inbox to use if you have more than one (work trips often land in the work inbox). It only reads mail: nothing is sent, labeled, archived or deleted.
2. **Finds your flights.** It runs several searches: airline senders, travel sites (Expedia, Booking.com and others), corporate travel tools (Concur, Navan, Egencia), card travel portals, plus keywords like "itinerary", "e-ticket" and "boarding pass". It starts from November of the previous year, since that's when people book January trips.
3. **Cleans them up.** One trip can show up five times (booking, check-in reminder, boarding pass, receipt...), so it keeps one copy of each flight. It keeps the latest version of a rescheduled flight, sets cancelled flights aside, lists flights that haven't happened yet separately, and asks you before counting a ticket bought for someone else.
4. **Reads the prices.** It takes the all-in total from each receipt and subtracts refunds. A round-trip price is split across its flights by distance. Bag and seat fees are added to their trip. On award tickets only the cash part counts as money, and the points are shown separately. Other currencies are converted at approximate rates, which are listed on the page. If a flight has no price in your email, the page says so instead of guessing.
5. **Builds the page** at `~/travel-wrapped/<year>/index.html` and opens it in your browser.
6. **Tells you what it found**, including anything it left out and why, so you can correct it ("I never took the Denver flight", "you missed my trip to Lisbon"). It fixes the data and rebuilds the page; it doesn't start over.

## Privacy

Everything stays on your computer. The page is a local file that isn't uploaded anywhere, and Claude won't publish it unless you ask. Confirmation codes, ticket numbers and loyalty numbers are never put on the page. Use **Hide $** before you share a screenshot if you don't want to show what you spent.

## Try it without email

See what it makes using the sample trips:

```bash
cd ~/.claude/skills/travel-wrapped
python3 scripts/build_dashboard.py examples/sample-flights.json --out /tmp/travel-wrapped-demo --today 2026-12-15 --open
```

You can also write your own `flights.json` by hand (copy the sample) and run the same command on it. Each flight needs only `date`, `from` and `to` (airport codes like `SFO`). Everything else (airline, flight number, times, cabin, prices) is optional and makes the page richer.

| Exit code | Meaning |
| --- | --- |
| `0` | Page built. A JSON summary prints with totals and any warnings. |
| `1` | Something in the input is wrong, such as a bad date or a missing airport code. |
| `2` | An airport isn't in the built-in list. Add it under `"airports"` with its city, country, latitude and longitude. |
| `3` | A price is in a currency with no exchange rate. Add it under `"fx"`. |

## What's in the repo

| Path | What it is |
| --- | --- |
| `SKILL.md` | The steps Claude follows: connect email, search, pull out flights and prices, build the page |
| `references/email-search.md` | Search queries, airline and travel site senders, tips for reading flights and prices |
| `scripts/build_dashboard.py` | Turns a flights JSON file into the web page (Python standard library only) |
| `assets/template.html` | The page itself: globe, charts, table, styles |
| `assets/airports.tsv` | About 185 major airports with coordinates and country |
| `examples/sample-flights.json` | Made-up trips for trying it out, and a template for the input format |
| `docs/screenshots/` | The images in this README |

## Good to know

- Distances are straight-line ("great-circle") distances between airports, so they are a bit shorter than the path the plane actually flew.
- When an email doesn't give a flight time, it's estimated from the distance and marked with `~`.
- CO₂ is a rough per-passenger estimate. Business and first class count for more because those seats take up more room on the plane.
- Spending only counts flights you've already taken this year. Money paid for later flights, and money lost on cancelled flights that weren't refunded, are listed separately under the total.
