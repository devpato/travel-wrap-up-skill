# Finding flight emails

Run several narrow searches instead of one broad one, then merge the IDs. Replace `YYYY` with the target year. Gmail syntax is shown; Outlook / Microsoft Graph search takes the same keywords (use `received>=YYYY-01-01` style date filters and `from:` / `subject:`).

## Date window

Bookings for early-year trips are often made the year before, so search from **YYYY-1/11/01** to the end of YYYY, and filter segments by departure date afterwards.

Gmail: `after:YYYY-1/10/31 before:YYYY+1/01/01`

## Queries

1. Subject keywords:
   `subject:(itinerary OR "e-ticket" OR eticket OR "flight confirmation" OR "booking confirmation" OR "trip confirmation" OR "your trip" OR "boarding pass" OR "check in" OR "reservation confirmed" OR receipt) (flight OR airline OR depart OR departure)`
2. Body phrases airlines use:
   `("confirmation code" OR "record locator" OR "booking reference" OR "PNR" OR "ticket number") (depart OR departure OR "flight")`
3. Airline senders (batch them, Gmail ORs within `from:`):
   `from:(aa.com OR delta.com OR united.com OR southwest.com OR jetblue.com OR alaskaair.com OR spirit.com OR flyfrontier.com OR allegiantair.com OR hawaiianairlines.com OR suncountry.com OR aircanada.ca OR westjet.com OR aeromexico.com OR volaris.com OR avianca.com OR latam.com OR copaair.com OR ba.com OR britishairways.com OR iberia.com OR airfrance.fr OR klm.com OR lufthansa.com OR swiss.com OR austrian.com OR brusselsairlines.com OR aerlingus.com OR tap.pt OR flytap.com OR ryanair.com OR easyjet.com OR vueling.com OR wizzair.com OR norwegian.com OR sas.se OR finnair.com OR icelandair.com OR turkishairlines.com OR thy.com OR emirates.com OR qatarairways.com OR etihad.com OR elal.com OR singaporeair.com OR cathaypacific.com OR jal.com OR ana.co.jp OR koreanair.com OR qantas.com OR airnewzealand.com OR virginatlantic.com OR virginaustralia.com OR airindia.com OR ethiopianairlines.com)`
4. Travel agencies and corporate travel tools:
   `from:(expedia.com OR booking.com OR kayak.com OR priceline.com OR orbitz.com OR travelocity.com OR hopper.com OR trip.com OR kiwi.com OR edreams.com OR concur.com OR navan.com OR tripactions.com OR egencia.com OR amextravel.com OR tripit.com)`
   Card travel portals (Chase, Capital One, Amex) send from generic domains: add `from:(chase.com OR capitalone.com) subject:(flight OR trip)` as its own query.
5. Cancellations and changes (so you can reconcile):
   `subject:(cancel OR cancelled OR canceled OR "schedule change" OR "itinerary change" OR "flight change" OR refund) (flight OR airline)`

6. Extras and refunds (for the money section):
   `subject:(receipt OR "purchase confirmation" OR "payment confirmation" OR "EMD" OR "baggage" OR "seat purchase" OR upgrade OR "refund") (flight OR airline OR trip)`

If the mailbox is huge, run query 3 first: airline senders are the highest-signal source.

## What to skip

- Promotional mail from airlines ("fares from $99", miles statements, newsletters). They match sender queries but contain no booking. A booking has a confirmation code and a specific flight number and date.
- Hotel and car bookings from OTAs (Expedia sends all three).
- Flight status alerts from apps for flights the user didn't book (FlightAware, TripIt shared trips of colleagues), unless the user's name is on them.

## Parsing tips

- Prefer the most structured part: many airline emails carry schema.org `FlightReservation` markup or a clean plaintext alternative. Gmail's `get_message`/`get_thread` plaintext is usually enough.
- Airports usually appear as IATA codes in parentheses, e.g. "Miami (MIA)". If only a city is given, use the main airport for that airline's route (ask if truly ambiguous, e.g. London or New York with no code).
- Flight numbers: carrier code + number, e.g. "DL 405". Codeshares list two numbers; use the operating carrier's.
- Durations like "3h 05m" -> `duration_min: 185`.
- Boarding passes are good evidence a flight was actually flown; a booking alone could have been cancelled later.
- A round trip booking contains two (or more) segments in one email. Read the whole itinerary, not just the first leg.

## Prices

- Look for "Total", "Total paid", "Amount charged", "Grand total" or "Total price". The fare breakdown (base fare, taxes, carrier-imposed fees) adds up to it; use the total.
- Airline confirmation emails sometimes omit the price and send a separate "receipt" or "e-ticket receipt" email. Check both before deciding a booking has no price.
- Award bookings show something like "60,000 miles + $5.60". Cash goes in `total`, miles in `points`.
- A change or upgrade often charges only the difference ("Additional collection", "Fare difference"). Record it as its own `fee`/`upgrade` booking with `for` pointing at the original, rather than replacing the original total.
- Currency: use the symbol or ISO code on the receipt. "$" alone on a non-US airline's site may be CAD, AUD, MXN and so on; check the site region or the card statement wording.
