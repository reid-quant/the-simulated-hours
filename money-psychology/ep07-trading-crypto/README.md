# Episode 07 · Why Your Brain Is Wired to Lose at Trading and Crypto

**You own this:** the feed only shows the moonshots, so chasing them feels like the smart move.

20,000 retail investors over ten years, each starting with $25,000 and adding $400 a month ($73,000 of their own money). Every person lives three lanes on the same market path: the **index** buyer who never touches it, the **active** trader chasing high-volatility bets, and the **90/10 firewall** (90% to the index, 10% to a "fun money" account that is never topped up once it blows up). Nominal dollars.

## Run it

```
pip install -r requirements.txt && python sim.py
```

Add `v` (`python sim.py v`) to also print the stress-test grid. The random seed is fixed (`SEED = 2026`), so you get the same numbers as the video. `results.txt` holds the full output of `python sim.py v`.

To redraw the data slides from the video (1920x1080 PNGs) from the same run:

```
python slides.py sim.py slides
```

The slides use Montserrat ExtraBold if it is installed and fall back to DejaVu Sans, then Pillow's default font.

## Hero numbers (run 12 Dec 2026)

| # | Result | Value |
|---|---|---|
| 1 | Median after ten years | index **$124K** · active **$29K** · 90/10 **$118K** (from $73K put in) |
| 2 | Active traders who ended with less than they put in | **76.5%** (about three in four) |
| 3 | Active traders who beat their own index lane | **13.2%** |
| 4 | Active traders who at least doubled the index (the screenshots) | **6.3%** |
| 5 | 90/10 firewall vs pure index | **95.5%** of the index median, about **4x** the active trader |
| 6 | Fun accounts that blew up | 73.6% |
| 7 | Stress tests | the active lane loses to the index at every drag (6.5 to 15 points) and swing (50% to 90%) tried; the 90/10 lane stays within 6% of the index |

## Inputs

| Input | Value | Status |
|---|---|---|
| Market | 9% a year expected, 16% volatility, monthly | ASSUMED (roughly the long-run US stock market, nominal) |
| Index fee | 0.05% a year | ASSUMED |
| Active exposure | 1.5x the market plus a 70%-a-year fat-tailed stock-specific swing | GUESS |
| Active drag | 6.5 points a year from fees, spreads and bad timing | SOURCED: Barber & Odean 2000, the households that traded most |
| Fun account blow-up | worth less than 25% of the money put in; after that its 10% goes to the index | ASSUMED |

## Studies and data in the video

- Ferster, C. B. & Skinner, B. F. (1957). *Schedules of Reinforcement* (variable reward schedules).
- Clark, L., Lawrence, A. J., Astley-Jones, F. & Gray, N. (2009). Gambling near-misses enhance motivation to gamble and recruit win-related brain circuitry. *Neuron*.
- Barber, B. M. & Odean, T. (2000). Trading Is Hazardous to Your Wealth. *Journal of Finance*.
- Chague, F., De-Losso, R. & Giovannetti, B. (2019). Day Trading for a Living? Working paper (Brazilian day traders).
- Shefrin, H. & Statman, M. (1985). The Disposition to Sell Winners Too Early and Ride Losers Too Long. *Journal of Finance*.
- Kahneman, D. & Tversky, A. (1979). Prospect Theory. *Econometrica*.
- Miller, D. T. & Ross, M. (1975), and Daniel, K., Hirshleifer, D. & Subrahmanyam, A. (1998), on self-attribution bias.

## What it can't see

Market returns are a simple bell curve, not history, and every lane faces the same one. "Active trading" is one blended style; real traders differ a lot, and some do beat the market. No taxes. The active trader never quits or changes style, which real people do.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
