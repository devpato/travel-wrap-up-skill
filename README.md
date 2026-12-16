# Travel Wrapped ✈️

A Claude skill that turns a year of flight emails into your own "year in travel" recap: a web page with a 3D globe and a little plane replaying every flight you took, how far you flew, how much you spent, and a pile of fun stats.

Ask Claude *"make my travel wrapped"* and it reads your inbox, finds every plane ticket from the year, and gives you the page. It works on your phone too.

**No technical skills needed.** There's nothing to install on your computer and no code to run. Claude does the work, and you get one file that opens in your web browser.

![Desktop: 3D globe replaying every flight](docs/screenshots/desktop-globe.png)

## Quickest way: paste this into Claude

Copy this message and send it to Claude:

```text
Make my travel wrapped for this year using the skill at
https://github.com/devpato/travel-wrap-up-skill
(read skills/travel-wrapped/SKILL.md there and follow it).
```

This works well in **Claude Code**. In the **Claude app** it only works if Claude can browse the web and create files in your chat, and even then it may not manage to read everything it needs. If it doesn't work, use the 5-minute setup below: it's the reliable way, and afterwards you only have to say *"make my travel wrapped"*.

If Claude says it can't read your email, connect it first (step 3 below).

## Get started (about 5 minutes)

You need a Claude account, and the email account your flight bookings go to (Gmail or Outlook).

1. **Download the skill:** [travel-wrapped.zip](https://github.com/devpato/travel-wrap-up-skill/raw/main/dist/travel-wrapped.zip). Keep the ZIP file as it is; don't unzip it.
2. **Add it to Claude.** In Claude, open **Settings** and find the **Skills** section (it's with the other capabilities). Click to upload a skill and choose the ZIP you downloaded. If Claude asks you to turn on **code execution and file creation**, turn it on: Claude needs it to make your page.
3. **Connect your email.** Still in **Settings**, open **Connectors** and connect **Gmail** or **Outlook**. Sign in when asked. Claude can only read your email; it won't send, delete or change anything.
4. **Ask for it.** Start a new chat and type: *Make my travel wrapped for this year.*
5. **Open your page.** When Claude is done, it gives you a file. Download it and double-click it: it opens in your web browser. You can also send it to your phone and open it there.

That's it. If something looks wrong, just tell Claude, for example *"I never took the Denver flight"* or *"you missed my trip to Lisbon"*, and it makes a new page.

> **Just want to see what it looks like?** Download [`docs/demo.html`](docs/demo.html) (click it, then the download button) and double-click it. It's a page made from a made-up year of trips.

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

*Screenshots use the made-up trips in [`sample-flights.json`](skills/travel-wrapped/examples/sample-flights.json).*

## What Claude does

1. **Reads your email.** It uses the email account you connected, and asks which one to use if you have more than one (work trips often land in the work inbox). It only reads: nothing is sent, labeled, archived or deleted.
2. **Finds your flights.** It searches for emails from airlines, travel sites (Expedia, Booking.com and others), company travel tools (Concur, Navan, Egencia) and credit card travel portals, plus words like "itinerary", "e-ticket" and "boarding pass". It starts from November of the previous year, since that's when people book January trips.
3. **Cleans them up.** One trip can show up five times (booking, check-in reminder, boarding pass, receipt...), so it keeps one copy of each flight. It keeps the latest version of a rescheduled flight, sets cancelled flights aside, lists flights that haven't happened yet separately, and asks you before counting a ticket you bought for someone else.
4. **Reads the prices.** It takes the full amount you paid from each receipt and subtracts refunds. A round-trip price is split across its flights by distance. Bag and seat fees are added to their trip. On award tickets only the cash part counts as money, and the points are shown separately. Other currencies are converted at approximate rates, which are listed on the page. If a flight has no price in your email, the page says so instead of guessing.
5. **Makes your page** and gives it to you (or opens it in your browser, if Claude is running on your computer).
6. **Tells you what it found**, including anything it left out and why, so you can correct it.

## Privacy

Your page is a file that only you have. It isn't put online, and Claude won't publish it unless you ask. Confirmation codes, ticket numbers and loyalty numbers are never put on the page. Use **Hide $** before you share a screenshot if you don't want to show what you spent.

## Questions

**Do I need to install anything?** No. Claude makes the page for you, and it opens in any web browser (Chrome, Safari, Edge, Firefox), on a computer or a phone.

**Does it need the internet?** To show the globe, yes: the globe and the earth pictures load from the internet when you open the page. The rest of the page works offline.

**My email isn't Gmail or Outlook.** If Claude has a connector for your email, it works. If not, save your flight emails or e-ticket PDFs and attach them in the chat, and Claude reads those instead.

**Some flights are missing.** Some airlines send the booking from a travel site or a work tool instead of the airline. Tell Claude the trip you're missing ("I flew to Lisbon in April") and it will look again or add it.

**Why are some prices marked ≈?** A round-trip receipt has one price for both flights, so the page splits it by distance. The total is exact; the split per flight is an estimate.

## For developers

### Install in Claude Code (as a plugin)

In Claude Code, run:

```text
/plugin marketplace add devpato/travel-wrap-up-skill
/plugin install travel-wrapped@devpato-skills
```

Or from a terminal:

```bash
claude plugin marketplace add devpato/travel-wrap-up-skill
claude plugin install travel-wrapped@devpato-skills
```

Then run `/reload-plugins` or start a new session. Get updates with `claude plugin marketplace update devpato-skills`, then `claude plugin update travel-wrapped@devpato-skills`.

**Without the plugin system:** copy the `skills/travel-wrapped` folder into `~/.claude/skills/` (for all projects) or a project's `.claude/skills/`.

In Claude Code the page is saved to `~/travel-wrapped/<year>/index.html` and opened in your browser.

### How it works

The page does all the math in the browser. `skills/travel-wrapped/assets/template.html` contains the page, the airport list, and the calculations: distances, totals, the money split, and the charts. Claude reads the emails, builds a trip-data object (see `SKILL.md` and `examples/sample-flights.json`), and replaces this one line of the template with it:

```js
const RAW = null; // __TRAVEL_DATA__
```

No Python, Node or build step. To make a page by hand, copy the template, put your own data on that line, and open the file.

Anything the page has to leave out (an airport it doesn't know, a currency without an exchange rate, a duplicate, a booking not linked to a flight) is listed under **Data notes** at the bottom of the page.

| Path | What it is |
| --- | --- |
| `skills/travel-wrapped/SKILL.md` | The steps Claude follows: connect email, search, pull out flights and prices, make the page |
| `skills/travel-wrapped/references/email-search.md` | Search queries, airline and travel site senders, tips for reading flights and prices |
| `skills/travel-wrapped/assets/template.html` | The page: globe, charts, table, styles, the airport list, and the calculations |
| `skills/travel-wrapped/examples/sample-flights.json` | Made-up trips: a full example of the trip data |
| `.claude-plugin/` | Plugin and marketplace settings for Claude Code |
| `dist/travel-wrapped.zip` | The skill folder zipped, for uploading to the Claude app |
| `docs/demo.html` | The sample trips made into a page, ready to open |
| `docs/screenshots/` | The images in this README |

After changing anything in `skills/travel-wrapped/`, rebuild the ZIP so app users get the change:

```bash
rm -f dist/travel-wrapped.zip && (cd skills && zip -qr ../dist/travel-wrapped.zip travel-wrapped -x '*.DS_Store')
```

### Good to know

- Distances are straight-line ("great-circle") distances between airports, so they are a bit shorter than the path the plane actually flew.
- The page knows about 185 major airports. Claude adds any others to the trip data with their coordinates.
- When an email doesn't give a flight time, it's estimated from the distance and marked with `~`.
- CO₂ is a rough per-passenger estimate. Business and first class count for more because those seats take up more room on the plane.
- Spending only counts flights you've already taken this year. Money paid for later flights, and money lost on cancelled flights that weren't refunded, are listed separately under the total.
