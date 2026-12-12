# Episode 09 · Why the "Wrong" Debt Strategy Actually Works Better

**You own this:** the math-optimal debt plan only works if you are still on it in month nine.

Two parts. First, exact arithmetic: $24,000 across four debts (a $1,200 card at 17%, $3,800 at 21%, $7,500 at 24% and an $11,500 loan at 19%) and $850 a month, paid off by **avalanche** (highest rate first) or **snowball** (smallest balance first). Second, behaviour: 20,000 borrowers per plan, with a chance of giving up that is high in year one and falls each time an account hits zero.

## Run it

```
pip install -r requirements.txt && python sim.py
```

The random seed is fixed (`SEED = 9`), so you get the same numbers as the video. A run takes a few seconds. `results.txt` holds the full output of `python sim.py`.

To redraw the data slides from the video (1920x1080 PNGs) from the same run:

```
python slides.py sim.py slides
```

The slides use Montserrat ExtraBold if it is installed and fall back to DejaVu Sans, then Pillow's default font.

## Hero numbers (run 12 Dec 2026)

| # | Result | Value |
|---|---|---|
| 1 | Debt-free | both plans in **39 months** |
| 2 | Interest paid | avalanche **$8,664** · snowball **$9,089** |
| 3 | Extra cost of snowball | **$425**, about $11 a month |
| 4 | First account at zero | avalanche month **18** · snowball month **4** |
| 5 | Borrowers who finished (behaviour run) | avalanche **47.7%** · snowball **59.9%** (+26%) |
| 6 | Snowball if freed minimums are spent, not rolled over | 49 months, $10,452 interest |
| 7 | When rates are far apart ($5K at 4%, $10K at 35%) | snowball costs $2,203 extra at $850 a month, $6,340 at $500 a month |

## Inputs

| Input | Value | Status |
|---|---|---|
| Debts and budget | four debts, $24,000, $850 a month | ASSUMED (example from the video) |
| Minimum payment | 2% of the balance, $25 floor; interest charged monthly (APR/12) | ASSUMED (a common card rule) |
| Monthly chance of giving up | 3.0% in year one, 1.5% after | GUESS |
| Drop in that chance per account closed | ×0.6 after one, ×0.35 after two, ×0.25 after three | GUESS |
| Personal persistence | lognormal spread, sigma 0.5 | GUESS |
| Surprise bills | 3% a month; ends the plan 25% of the time before any account is closed, 10% after | GUESS |

Part 1 is exact arithmetic. Every behaviour number in part 2 depends on the guessed quit risks above. They were chosen before the run and not fitted to any data or tuned to hit the script.

## Studies and data in the video

- Gal, D. & McShane, B. B. (2012). Can Small Victories Help Win the War? Evidence from Consumer Debt Management. *Journal of Marketing Research*.
- Kettle, K. L., Trudel, R., Blouin, S. J. & Häubl, G. (2016). Repayment Concentration and Consumer Motivation to Get Out of Debt. *Journal of Consumer Research*. ("Goal-gradient" is our label for the effect, close to but not their exact term.)

## What it can't see

One debt mix and one budget. With rates this close together, snowball costs little; when rates are far apart it can cost thousands. No new borrowing, no rate changes, no balance transfers. The behaviour model is a story in numbers, not a measurement of real borrowers.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
