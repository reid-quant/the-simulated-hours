# Episode 05 · Why Buying Your "Dream House" Makes You Less Happy

**You own this:** the bigger house further out usually costs you money, time and calm, and the extra equity doesn't pay it back.

One household that could buy either house, lived 20,000 times for 30 years. The **dream** house costs $575,000 and is 45 minutes from work each way. The **modest** house costs $400,000 and is 15 minutes away. Same income, same starting savings, same markets, layoffs and repair luck. All money is in today's dollars.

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
| 1 | Extra cost of the dream house in year one | **$1,800 a month** (housing + commute); 54% of take-home vs 36% |
| 2 | Extra time in the car over 30 years | **6,900 hours**, 5 hours a week, 3.3 full working years |
| 3 | Money into the house that never becomes equity | **$420K more** (interest, tax, insurance, upkeep, repairs) |
| 4 | Net worth at year 30 (median) | dream **$1.95M** · modest **$2.27M** (paired gap $310K) |
| 5 | Where the gap comes from | dream builds **$220K more equity**, modest invests **$540K more** |
| 6 | Pushed into card or loan debt | dream **25.3%** · modest **0.7%** |
| 7 | Dream house ends richer | **9.9%** of lives; 22.2% in the hottest 10% of housing markets |

## Inputs

**These are plausible guesses, not data.**

| Input | Value |
|---|---|
| Household | $140K gross, 75% take-home, $90K cash on moving day, $40K other living costs |
| Mortgage | 10% down, 3% closing costs, 6.5% 30-year fixed |
| Running costs | property tax 1.1%, insurance 0.4%, upkeep 1% of value a year; dream house +$3K a year for size |
| Commute | $0.30 a mile (fuel and wear only), ~33 mph, 230 work days |
| Markets | stocks 5% real (16% spread), house prices 1% real (6% spread), inflation 2.5% |
| Bad luck | 4% yearly chance of a half-pay year; 6% yearly chance of a repair costing 4% of the home's value; 12% debt when cash runs out |
| Raises | 1.2% real ±3; half of every raise drifts into lifestyle in both lives |

**Fairness choices, all in the dream house's favour:** the full home value counts at year 30 with no selling costs, the commute is costed cheaply, and the modest family *spends* half of its monthly advantage ($900 a month) on enjoying life and only invests the other half.

## Studies in the video

- Schkade, D. & Kahneman, D. (1998). Does Living in California Make People Happy? A Focusing Illusion in Judgments of Life Satisfaction. *Psychological Science*.
- Dunn, E., Wilson, T. & Gilbert, D. (2003). Location, Location, Location: The Misprediction of Satisfaction in Housing Lotteries. *Personality and Social Psychology Bulletin*.
- Nakazato, N., Schimmack, U. & Oishi, S. (2011). Effect of Changes in Living Conditions on Well-Being: A Prospective Top-Down Bottom-Up Model. *Social Indicators Research*.
- Kahneman, D., Krueger, A., Schkade, D., Schwarz, N. & Stone, A. (2004). A Survey Method for Characterizing Daily Life Experience: The Day Reconstruction Method. *Science*.
- Stutzer, A. & Frey, B. (2008). Stress That Doesn't Pay: The Commuting Paradox. *Scandinavian Journal of Economics*.

## What it can't see

One household, two houses, one city. No school districts, no extra kids' bedrooms, no remote work, no refinancing. House prices and stock returns are simple bell curves, not history. Happiness isn't scored here; the money, time and debt numbers come from the model, and the happiness side comes from the studies above.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
