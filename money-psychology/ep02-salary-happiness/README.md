# Episode 02 · The Exact Salary Where Money Stops Making You Happier

**You own this:** the salary where more money stops helping isn't one number. It moves, and how you spend your raises decides where it lands.

20,000 careers, 30 years each, with starting pay spread from about $25,000 to $500,000. Every career is lived twice with the same pay, markets, layoffs and raises: once by an **upgrader** (90% of every raise becomes lifestyle, and their circle of friends moves up with them) and once by an **anchor** (half of each raise into lifestyle, same circle, the rest builds a cushion). Each year gets a 0 to 100 "how did today feel" score. All money is in today's dollars.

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
| 1 | Pay where another $10K adds less than 0.1 point | anchor **$109K** · upgrader **$169K** |
| 2 | Upgrader pay needed to match an anchor on $100K | **$201K** (anchor on $60K = upgrader on $99K) |
| 3 | Years 10–30 with real money worry | upgrader **34.1%** · anchor **14.6%** |
| 4 | Worried years per career (median) | upgrader **8** · anchor **4** |
| 5 | Upgrader a little happier in a given year (years 10–30) | **58.6%** of years |
| 6 | Anchor happier on average over the whole career | **63.7%** of careers |

## How the happiness score works

Four parts, each shaped on a study. **The weights are model choices, not measured constants.**

| Part | Value | Based on |
|---|---|---|
| Spending | +4 points per doubling of what you spend | log-income shape, Killingsworth 2021 |
| Adaptation | half of each gain fades as your habit level catches up (40% of the gap a year) | Brickman et al. 1978; Di Tella et al. 2010 |
| Comparison | −1.5 points per doubling of what your circle spends | Luttmer 2005 |
| Money worry | up to −8 points when your cushion is under 6 months of spending (a bit more in debt) | ASSUMED |

## Other inputs

| Input | Value | Status |
|---|---|---|
| Needs floor | $30K a year that can't be cut | ASSUMED |
| Starting pay | lognormal, median $55K | ASSUMED (chosen so the curve covers every salary) |
| Starting savings | 15% of pay above the needs floor, both lives | ASSUMED |
| Stock return / raises / layoffs / debt | 5% real (16% spread) / 1.5% real ±3, 8% chance of a 12% promotion / 4% chance of a no-pay year / 12% | ASSUMED, same world as Episode 01 |
| Anchor's circle | spending drifts up 1% a year | ASSUMED |

## Studies in the video

- Kahneman, D. & Deaton, A. (2010). High income improves evaluation of life but not emotional well-being. *PNAS*.
- Killingsworth, M. A. (2021). Experienced well-being rises with income, even above $75,000 per year. *PNAS*.
- Killingsworth, M. A., Kahneman, D. & Mellers, B. (2023). Income and emotional well-being: A conflict resolved. *PNAS*.
- Di Tella, R., Haisken-DeNew, J. & MacCulloch, R. (2010). Happiness adaptation to income and to status in an individual panel. *Journal of Economic Behavior & Organization*.
- Solnick, S. & Hemenway, D. (1998). Is more always better? A survey on positional concerns. *Journal of Economic Behavior & Organization*.
- Luttmer, E. F. P. (2005). Neighbors as Negatives: Relative Earnings and Well-Being. *Quarterly Journal of Economics*.
- Dunn, E., Aknin, L. & Norton, M. (2008). Spending money on others promotes happiness. *Science*.

Slides marked SKETCH in `slides.py` draw the shape a study reported, not this model's data.

## What it can't see

Happiness is not money. The score only knows spending, habit, comparison and money worry; health, people, work and luck in love are all left out. The four weights are guesses that give the studies' shapes, so the exact bend ($109K, $169K) moves if you change them. Try `A`, `THETA`, `C` and `W` at the top of `sim.py`.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
