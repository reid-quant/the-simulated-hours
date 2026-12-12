# Episode 01 · Psychology of People Who Quietly Get Rich

**You own this:** a bigger salary doesn't decide who ends up wealthy. What you let each raise turn into does.

Two people live 30 years through the same markets, layoffs and raise luck. The visible spender starts on $95,000, saves 15%, lets 90% of every raise become a bigger lifestyle and pays 1% in fund fees. The quiet builder starts on $60,000, automates 20%, lets only half of each raise into lifestyle and pays almost nothing in fees. The career is played out 20,000 times. All money is in today's dollars.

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

## Hero numbers (run 11 Dec 2026)

| # | Result | Value |
|---|---|---|
| 1 | Lifetime pay, spender vs builder (median) | **$4.23M vs $2.46M** (spender earns about $1.76M more) |
| 2 | Wealth at year 30 (median) | spender **$670K** · builder **$1.23M** |
| 3 | Builder ends richer with the same luck | **100%** of careers (76.9% when paired with a spender who had different luck) |
| 4 | When the builder pulls ahead | **year 7** (median); the spender is ahead at year 5 in 66.8% of careers |
| 5 | Savings rate in year 30 (median) | spender **11.7%** · builder **38.5%** |
| 6 | What a 1% fee would cost the builder | **$150K** over 30 years |
| 7 | Ever in debt | spender **21.3%** · builder **13.2%** |

## Inputs

| Input | Value | Status |
|---|---|---|
| Stock fund return | 5% real a year, 16% spread | ASSUMED |
| Raises | 1.5% real a year (±3 points), 8% yearly chance of a 12% promotion; spender gets +0.5 point | ASSUMED |
| Year with no pay | 4% chance a year; spending is trimmed 25% that year | ASSUMED |
| Debt when savings run out | 12% a year | ASSUMED |
| Spender | $95K start, saves 15%, 90% of each raise to lifestyle, 1% fees | ASSUMED |
| Builder | $60K start, saves 20%, 50% of each raise to lifestyle, 0.05% fees | ASSUMED |

## Studies in the video

- Agarwal, S., Mikhed, V. & Scholnick, B. (2020). Peers' Income and Financial Distress: Evidence from Lottery Winners and Neighboring Bankruptcies. *Review of Financial Studies*.
- Brickman, P., Coates, D. & Janoff-Bulman, R. (1978). Lottery Winners and Accident Victims: Is Happiness Relative? *Journal of Personality and Social Psychology*.
- Madrian, B. & Shea, D. (2001). The Power of Suggestion: Inertia in 401(k) Participation and Savings Behavior. *Quarterly Journal of Economics*.
- Thaler, R. & Benartzi, S. (2004). Save More Tomorrow: Using Behavioral Economics to Increase Employee Saving. *Journal of Political Economy*.
- Whillans, A., Dunn, E., Smeets, P., Bekkers, R. & Norton, M. (2017). Buying time promotes happiness. *PNAS*.

## What it can't see

Two made-up people, not real households. Market returns are drawn from a simple bell curve, not replayed from history. No taxes, no house, no kids, no inheritance. The spender's 90% lifestyle creep and the builder's 50% are the whole story, and they are my choices: change `creep` and `save_rate` in `career(...)` and see where the lines cross.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
