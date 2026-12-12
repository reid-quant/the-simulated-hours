# Episode 06 · The Real Math of Quitting Your Job to Start a Business

**You own this:** "burn the boats" sounds brave, but the cash runs out long before most ideas have time to work.

20,000 founders over five years, each with one business idea played two ways on the same luck. **Cold turkey** quits the day job on day one and lives off $35K of savings. The **side-builder** keeps the job, builds at 60% speed, goes full-time only once the business covers core bills (three-month average), and kills the idea at month 18 if it still isn't bringing in real money. All money is in today's dollars.

## Run it

```
pip install -r requirements.txt && python sim.py
```

The random seed is fixed (`SEED = 2026`), so you get the same numbers as the video. A run takes a few seconds. `results.txt` holds the full output of `python sim.py`.

To redraw the data slides from the video (1920x1080 PNGs) from the same run:

```
python slides.py sim.py slides
```

The slides use Montserrat ExtraBold if it is installed and fall back to DejaVu Sans, then Pillow's default font.

## Hero numbers (run 12 Dec 2026)

| # | Result | Value |
|---|---|---|
| 1 | Cold turkey went broke within five years | **61.2%** (about three in five); median month of going broke: 13 |
| 2 | Cold turkey survived five years | **38.8%** |
| 3 | Side-builder made it full-time | **51.5%**, and went broke **0%** of the time |
| 4 | Median cash at month 60 | side-builder **$125K** (all runs) · cold turkey $56K |
| 5 | Side-builder's edge | **1.33x** the cold-turkey survival rate (about a third better) |
| 6 | Hit the month-18 kill switch | **37.9%**, walking away with about **$20K more** than they started with (median) |
| 7 | Same idea: cold turkey went broke but the side-builder made it | 12.7% |
| 8 | Stress tests | side speed 40% → 45% full-time · 80% → 55% · stricter kill bar ($3K a month) → 28% full-time |

## Inputs

| Input | Value | Status |
|---|---|---|
| Savings at the start | $35K | ASSUMED |
| Core living bills | $3,000 a month | ASSUMED |
| Business running costs | $400 a month | ASSUMED |
| Day-job take-home | $4,200 a month | ASSUMED |
| Mature revenue of an idea | lognormal, median $3,000 a month, sigma 1.1 (about half of ideas can ever cover the bills) | GUESS |
| Ramp time | lognormal, median 15 full-time months, sigma 0.5; month-to-month noise ±25% | GUESS |
| Side-builder speed | 60% of a full-time founder | GUESS |
| Kill switch | month 18, if revenue is under $1,000 a month | ASSUMED |
| "Broke" | cash below zero; the founder goes back to work | ASSUMED |

All guesses were set once, before the first run, and were not tuned to hit any number in the script.

## Studies and data in the video

- Raffiee, J. & Feng, J. (2014). Should I Quit My Day Job? A Hybrid Path to Entrepreneurship. *Academy of Management Journal*.
- Cooper, A. C., Woo, C. Y. & Dunkelberg, W. C. (1988). Entrepreneurs' Perceived Chances for Success. *Journal of Business Venturing*.
- Mani, A., Mullainathan, S., Shafir, E. & Zhao, J. (2013). Poverty Impedes Cognitive Function. *Science*.
- Abraham Wald's work on WWII bomber damage (survivorship bias).

## What it can't see

One savings pot, one bill size and one idea per founder. Founders can't borrow, pivot, raise money or cut their bills. The side-builder's slower speed is a single dial, and the kill-switch bar is a choice, not a law. Real hybrid founders also burn out, which this model does not count.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
