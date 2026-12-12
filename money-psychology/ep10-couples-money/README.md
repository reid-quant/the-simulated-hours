# Episode 10 · The Money Habit That Breaks Most Couples

**You own this:** two people managing money in silos is how surprise bills turn into blame and card debt.

20,000 twenty-year marriages between a natural saver and a natural spender, $130,000 combined pay, same markets and same surprise bills. Only the money system changes. **A, uncoordinated:** separate accounts, each person saves whatever is left over, no shared emergency fund. **B, yours, mine and ours:** pay lands in a joint account, bills and 18% automated savings come out first (a shared cash cushion fills first), then equal fixed fun money for each partner. All money is in today's dollars.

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
| 1 | Median net worth after 20 years | A **$180K** · B **$590K** |
| 2 | The gap | **$410K** (median per-couple gap $420K); B richer in 100% of couples |
| 3 | Average savings rate | A 8.2% · B 18.0% |
| 4 | High-stress money years (year ends with more than $5K of card debt) | A about **3** · B about **0** (0.02; none at all for 98% of couples) |
| 5 | Same run in future dollars (2.5% inflation) | A $280K · B $920K |
| 6 | Stress tests | no surprise bills → $330K vs $740K · a bill every ~15 months → $70K vs $500K · one every ~3 years → $240K vs $650K |

## Inputs

| Input | Value | Status |
|---|---|---|
| Combined pay | $130K, real growth 1% a year ± noise | ASSUMED |
| Stocks | 5% a year after inflation, 16% volatility; cash earns 0% | ASSUMED (long-run US shares, rounded down) |
| Surprise bills | one every ~2 years on average, $5K–$15K each | GUESS |
| A: savings | saver ~6% of pay, spender ~2%, each ±2 points a year; saver keeps up to $8K in cash | GUESS |
| A: who gets the bill | 50/50; saver's cash pays first, the rest goes on a card | GUESS |
| B: savings | 18% automated, $20K shared cushion filled first | ASSUMED (from the video) |
| Card debt | 22% APR, paid off from savings before anything is invested | ASSUMED |
| "High-stress money year" | a year that ends with more than $5K of card debt | ASSUMED (definition) |

## Studies and data in the video

- Dew, J., Britt, S. & Huston, S. (2012). Examining the Relationship Between Financial Issues and Divorce. *Family Relations*.
- Rick, S. I., Small, D. A. & Finkel, E. J. (2011). Fatal (Fiscal) Attraction: Spendthrifts and Tightwads in Marriage. *Journal of Marketing Research*.
- Olson, J. G., Rick, S. I., Small, D. A. & Finkel, E. J. (2023). Common Cents: Bank Account Structure and Couples' Relationship Dynamics. *Journal of Consumer Research*.
- Bankrate / YouGov survey on financial infidelity (January 2025).

## What it can't see

The whole gap comes from the savings rate and from who carries surprise bills, both set by assumption. It does not model divorce, kids, job loss, taxes or how happy either partner is. Real couples with separate accounts can save just as much; the model's A couple is the uncoordinated kind by design.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
