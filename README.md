# Travel Wrapped skill

A Claude skill that builds your "year in travel" recap from your flight emails.

It connects to your mailbox (Gmail, Outlook or any email connector), finds every plane ticket from the year, and generates a local website that opens in your browser:

- 3D globe with a little plane replaying every flight
- Table of every flight, sortable, mobile friendly
- Distance flown in km or miles, hours in the air, countries, airports, airlines
- Money spent on flights: total, per flight, per km/mile, extras, points used, spend by month and airline (with a "Hide $" button for screenshots)
- Fun facts: laps around the Earth, % of the way to the Moon, longest and shortest flight, most flown route, red-eyes, CO2 estimate

Everything stays on your machine. Claude only reads your email; it never sends, labels or deletes anything.

## Install

Clone into your Claude skills folder:

```bash
git clone https://github.com/devpato/travel-wrap-up-skill.git ~/.claude/skills/travel-wrapped
```

Then ask Claude something like "make my travel wrapped for this year" or "how much did I fly and spend on flights this year?".

## How it works

| Path | What it is |
| --- | --- |
| `SKILL.md` | The workflow Claude follows: connect email, search, extract flights and prices, build the page |
| `references/email-search.md` | Search queries, airline and agency senders, parsing and price tips |
| `scripts/build_dashboard.py` | Turns a flights JSON file into `index.html` (Python 3.9+, standard library only) |
| `assets/template.html` | The page (globe.gl loaded from a CDN, data embedded) |
| `assets/airports.tsv` | About 185 major airports with coordinates and country |

You can also run the script yourself on a JSON file you write by hand. See the shape in `SKILL.md`:

```bash
python3 scripts/build_dashboard.py flights.json --out ~/travel-wrapped/2026 --open
```

## Notes

- Distances are great-circle between airports. Flight times without a duration in the email are estimated from distance. CO2 is a rough per-passenger estimate.
- Round-trip prices are split across their flights by distance. Other currencies are converted at approximate rates you can see on the page.
- The globe needs an internet connection to load; the rest of the page works offline.
