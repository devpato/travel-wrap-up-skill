# Travel Wrapped ✈️

A Claude skill that turns your flight emails into a "year in travel" page: a 3D globe replaying every flight, distance flown, money spent and fun stats. Nothing to install, works on phones.

![Travel Wrapped](docs/screenshots/desktop-globe.png)

## Use it

**Quickest:** send this to Claude (works best in Claude Code):

```text
Make my travel wrapped for this year using the skill at
https://github.com/devpato/travel-wrap-up-skill
```

**Claude app (reliable way):**

1. Download [travel-wrapped.zip](https://github.com/devpato/travel-wrap-up-skill/raw/main/dist/travel-wrapped.zip).
2. In Claude **Settings**, upload it under **Skills**, and connect **Gmail** or **Outlook** under **Connectors**.
3. Ask: *"Make my travel wrapped."* Download the file Claude gives you and double-click it.

**Claude Code:**

```text
/plugin marketplace add devpato/travel-wrap-up-skill
/plugin install travel-wrapped@devpato-skills
```

Want a preview first? Download [`docs/demo.html`](docs/demo.html) and open it.

## What you get

- 3D globe with a plane flying each trip in order
- Flights, km/miles, hours in the air, countries, airports, airlines
- Money spent: total, per flight, extras, points, spend by month and airline (with a **Hide $** button)
- Fun facts: laps around the Earth, % to the Moon, longest flight, red-eyes, CO₂
- A sortable table of every flight

<p>
  <img src="docs/screenshots/desktop-money.png" width="520" alt="Money spent">
  <img src="docs/screenshots/mobile-globe.png" width="180" alt="Mobile">
</p>

Claude only reads your email (never sends or deletes), and the page stays on your device.

## How it works

Claude finds the flights and prices in your email and writes them into one line of [`template.html`](skills/travel-wrapped/assets/template.html). The page does all the math in the browser. Instructions are in [`SKILL.md`](skills/travel-wrapped/SKILL.md); after editing the skill, rebuild the ZIP:

```bash
rm -f dist/travel-wrapped.zip && (cd skills && zip -qr ../dist/travel-wrapped.zip travel-wrapped -x '*.DS_Store')
```
