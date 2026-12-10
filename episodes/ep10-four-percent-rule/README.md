# Episode 10 · The 4% Retirement Rule Breaks in 2026 (Simulated 50,000 Times)

**You own this:** every retirement calculator multiplies your spending by 25 because of the 4% rule. If the safe number is 3%, the same retirement needs 33 times your spending: $1.33 million instead of $1 million for the same $40,000 a year.

One retiree, 65, with $1,000,000 in 60% stocks and 40% government bonds, takes out a fixed slice of the starting pot each year (3%, 4% or 5%), raised with inflation, for 30 years. A run fails if the money runs out before 95. The 30 years of markets are replayed 50,000 times from real US years 1926–2022. The same runs are then started from today's prices, given a health bill that rises faster than inflation, sorted by how bad their first five years were, and played backwards.

## Run it

```
pip install -r requirements.txt && python sim.py
```

`python sim.py v` also prints every stress test from the video. The random seed is fixed (`SEED = 20261122`), so you get the same numbers as the video. Both runs take a few seconds.

## Hero numbers (run 22 Nov 2026)

| # | Result | Value |
|---|---|---|
| 1 | The 4% rule runs out before 95 | **6 of 100** on history → **33 of 100** starting from today (28 from today's prices and yields alone; health costs add 5) |
| 2 | What a lower safe rate does to your target | 25× → 33× spending: **$1.0M → $1.33M** for the same $40,000 a year |
| 3 | The other two retirees, from today | **3%: 8 of 100 · 5%: 63 of 100** |
| 4 | A crash in the first five years (worst fifth, stocks down about 40%) | 4% runs out in **71 of 100**; the typical one is broke at **87** |
| 5 | Twist: the same crash runs played backwards | **71 → 12 of 100** |

Also in the video: on history, 3% fails under 1 in 100 and 5% fails 22 · today's CAPE of 40 has gone with about 0% a year from stocks over the next ten years (−0.1%, R² 0.33) · bonds pay 2.6% over inflation now, against 1.6% in the history · inflation 2 points hotter than bonds are priced for, for ten years: 41 · after an early crash the 4% pot is $640,920 at 70, so $40,000 is 6.2% of it · 5% with an early crash: 95 of 100, typically broke at 83, by 78 in 3 of 100 · prices ignored: 7 · stocks 2 points better or worse than the estimate: 23 and 45 · the real 1968 retiree runs dry after 27 years; the real 2000 retiree still has $547,500 after 23 · a 10% pay cut while the pot is under $800,000: 23; a 20% cut: 14 · highest rate that lasts in 90 of 100: 3.1% from today, 4.3% on history.

`results.txt` holds the full output of `python sim.py v`.

## How it works

Each run builds 30 years out of real US years from 1926 to 2022, taken in five-year blocks. Stocks are the S&P 500 with dividends; bonds are a 10-year government bond held for a year at a time; both are after inflation and a 0.1% fund fee. The "from today" runs change only the first ten years: stocks earn what today's price (CAPE 40.3) has gone with in the past, from a regression on the same data, and bonds earn today's real yield. Every year the retiree takes out the year's spending, then the pot grows.

## Inputs

| Input | Value | Status |
|---|---|---|
| Pot and mix | $1,000,000 at 65, 60% stocks / 40% 10-year government bonds, rebalanced yearly | ASSUMED (Bengen's original study used 50% to 75% stocks) |
| Fund costs | 0.1% a year | ASSUMED |
| Horizon | 30 years, to 95 | ASSUMED: the horizon the 4% rule was built for |
| Market history | real US years 1926–2022, reshuffled in 5-year blocks | SOURCED: `data/shiller_sp500_monthly.csv`, a copy of github.com/datasets/s-and-p-500 (Shiller) taken 21 Nov 2026; its inflation data stops in December 2022 |
| Today's stock price | CAPE 40.3 | SOURCED: CFA Institute Enterprising Investor, 18 Nov 2026 |
| What that price does | first 10 years of stocks at −0.1% a year after inflation instead of 6.9% | ESTIMATED by a regression on the same data (88 starting years, R² 0.33), stretched to a CAPE history has only reached once. That it lasts ten years is ASSUMED |
| Today's bond yield | 10-year real yield 2.6% for the first 10 years | SOURCED: 10-year real Treasury yield on 30 Oct 2026, as reported |
| Health costs | 15% of the budget rises 2 points a year faster than inflation | ASSUMED (at +1 point the result is 30 of 100, at +3 points 36) |
| "A crash in years 1–5" | the fifth of runs with the worst first five years of stocks | a definition, not a forecast |
| The pay cut | spending drops 10% (or 20%) in any year the pot is under $800,000 | ASSUMED: a simple version of "guardrails" |

## What it can't see

Social Security, pensions and annuities. Taxes on withdrawals. Part-time work, downsizing, or any change of plan except the one pay-cut rule. Real retirees tend to spend less as they age, which helps. The 2026 result leans almost entirely on one assumption, that expensive stocks earn less over the next ten years; that has explained about a third of what happened next in the past, and without it the 4% rule fails 7 times in 100. The valuation and yield effects switch off after year 10. Bonds are modelled as a 10-year government bond held a year at a time, which is why the real 1968 retiree runs dry after 27 years here and lasts 30 in Bengen's own tables. A 30-year horizon: an early retiree needs a lower rate than any shown here.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
