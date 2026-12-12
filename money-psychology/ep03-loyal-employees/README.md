# Episode 03 · Why Loyal Employees Quietly Lose $350,000

**You own this:** staying at one employer for decades feels safe, and the cost doesn't show up until your forties.

20,000 careers from 25 to 65, each lived twice with the same raises, promotions and markets. The **stayer** never leaves their first employer. The **mover** changes employer every two to four years until 40 (four moves on median), then settles. Switching isn't free here: some moves have unpaid gaps, the employer match is lost in the first year, and new hires get laid off more often. All money is in today's dollars.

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
| 1 | **Title number:** a careful mover who banks half of every switch raise retires richer than the stayer by | **$350K** ($1.48M at 65), ahead in **81.3%** of careers |
| 2 | Extra lifetime pay, mover vs stayer (median) | **$280K** (about $560K in future dollars at 2.5% inflation); mover earns more in **75.5%** of careers |
| 3 | The gap builds late | about $10K by 35 · $36K by 40 · $127K by 50 · $284K by 65 |
| 4 | Switches that paid less than staying | **1 in 3**; 82.5% of movers make at least one losing move |
| 5 | A careless mover's wealth lead at 65 | only **$30K** |
| 6 | Extra raise a stayer needs to break even | **0.38 points** a year |
| 7 | Stress tests | weak market (+1 point premium) → $40K gap · no premium → stayer ahead $70K · hot market (+5 points) → $540K · only two early moves → $120K |

## Inputs

| Input | Value | Status |
|---|---|---|
| Start pay | $55K | ASSUMED |
| Stayer raise | real raise falls from 2.2% at 25 to 0% by 65, ±2.5 points; 6% yearly chance of a 10% promotion | SOURCED loosely: Atlanta Fed Wage Growth Tracker, job stayers ~3.6% nominal, 1997–2025 |
| Switch premium | +3 points over a normal raise on average, ±7 points | GUESS between Atlanta Fed (~0.7 points, broad definition) and ADP Pay Insights July 2026 (changers 7.0% vs stayers 4.4%) |
| Switch timing | every 2–4 years, only in the first 15 years | GUESS shaped by Topel & Ward 1992 |
| Unpaid gap | 1 in 4 switches has ~2 unpaid months | GUESS |
| Layoffs | 5% a year as a new hire, 2.5% otherwise; costs ~4 months of pay and a 5% pay cut | GUESS |
| Saving | 10% of pay plus a 4% match (no match in the first year at a new firm), invested at 5% real ±16% | ASSUMED |
| Careful mover | offer lined up (no gap), signing bonus replaces the lost match | ASSUMED |

## Studies and data in the video

- Samuelson, W. & Zeckhauser, R. (1988). Status Quo Bias in Decision Making. *Journal of Risk and Uncertainty*.
- Stanley, M. L., Neck, C. B. & Neck, C. P. (2023). Loyal workers are selectively and ironically targeted for exploitation. *Journal of Experimental Social Psychology*.
- Levitt, S. D. (2021). Heads or Tails: The Impact of a Coin Toss on Major Life Decisions and Subsequent Happiness. *Review of Economic Studies*.
- Topel, R. & Ward, M. (1992). Job Mobility and the Careers of Young Men. *Quarterly Journal of Economics*.
- Federal Reserve Bank of Atlanta, Wage Growth Tracker (job stayers vs job switchers).
- ADP Research, Pay Insights (job changers vs job stayers).

## What it can't see

One starting salary and one career shape for everyone. The switch premium is the dial that decides everything: with no premium at all the stayer comes out ahead. It ignores pensions, vesting, the value of a boss who knows you, and how much people simply like their job. Market returns are a simple bell curve, not history.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
