# Episode 08 · Never Pay Off Your Mortgage Early? We Ran the Math.

**You own this:** if you have a mortgage, you make this choice every single month. Paying nothing extra is a choice too.

Two neighbors have the same $400,000 30-year fixed mortgage and the same spare $500 a month. Sam sends her $500 to the mortgage, and the month the loan is gone she invests the whole old payment plus the $500. Dana pays the mortgage on schedule for 30 years and puts her $500 into an index fund from month one. They spend exactly the same dollars every month for 360 months, and both own the house at the end. The only thing compared is the fund each one is holding at month 360, after tax, in today's dollars. The 30 years of markets are replayed 20,000 times from real US history.

## Run it

```
pip install -r requirements.txt && python sim.py
```

`python sim.py v` also prints every stress test from the video. `python sim.py fan out.csv 0.03` writes the month-by-month paths behind the fan chart. The random seed is fixed (`SEED = 20261122`), so you get the same numbers as the video. The short run takes about ten seconds; the `v` run takes several minutes.

## Hero numbers (run 22 Nov 2026)

| # | Result | Value |
|---|---|---|
| 1 | 3% mortgage: investing the $500 beats paying down | **94 of 100** futures, middle run **$209K** ahead (10th to 90th percentile: +$26K to +$704K) |
| 2 | 7% mortgage: investing the $500 beats paying down | **72 of 100**, middle run **$92K** ahead; the roughest tenth end **$86K or more behind** |
| 3 | The breakeven mortgage rate (a coin flip) | **9.1%** (9.14%; 9.12–9.14% across four random seeds) |
| 4 | Twist: the investor doesn't invest all of it | invests $400 of the $500 → breakeven **7.6%** · invests half → **4.2%** (at 7% she then loses 78 of 100) |
| 5 | Stress test: stocks 2 points a year weaker | breakeven **7.2%**; at a 7% mortgage it is **52 of 100** |

Also in the video: 5% mortgage, 87 of 100 and $158K ahead · the payer at 3% is debt free 9.6 years early and skips $72K of interest; at 7%, 10.8 years early and $230K · $250 or $1,000 a month instead of $500: breakeven still 9.1% · the payer invests only half her freed payment: the investor wins 98 of 100 at 7% · stocks 3 points weaker: 6.2% · tax-free retirement account: 9.9% · interest deducted at 22%: 11.7% · year 10 at 7%: the payer owes $87K less, both still pay $2,661 a month, the investor's fund is $99K after tax.

Not in the video: at 7.28% (the 30-year average on 19 Nov 2026) investing won 70 of 100 by a median $81K · on 1976–2022 history only, the breakeven is 10.2%.

`results.txt` holds the full output of `python sim.py v`.

## How it works

Each run builds a 30-year future out of real US months from January 1926 to December 2022, taken in five-year blocks so each month's stock return stays next to that month's inflation. Every month the model works out what each neighbor sends to the fund, grows the fund, taxes the dividends, and at month 360 taxes the gain. The breakeven is the mortgage rate at which the investor wins exactly half the 20,000 futures.

## Inputs

| Input | Value | Status |
|---|---|---|
| Mortgage | $400,000, 30-year fixed | ASSUMED: round number (MBA's average purchase loan was $473,600 in May 2026) |
| Spare money | $500 a month, never raised | ASSUMED: the breakeven is the same at $250 and at $1,000 |
| Mortgage rates tested | 3%, 5%, 7%, and the breakeven search | ASSUMED rates. SOURCED: Freddie Mac 30-year average 7.28% on 19 Nov 2026 |
| Stock prices, dividends, inflation | real US months, Jan 1926 – Dec 2022 | SOURCED: `data/shiller_sp500_monthly.csv`, a copy of github.com/datasets/s-and-p-500 (Shiller) taken 21 Nov 2026 |
| Tax on the fund | 15% on dividends every year, 15% on the gain at the end, no state tax | ASSUMED |
| Fund fee | 0.05% a year | ASSUMED |
| Mortgage interest deduction | none in the base case | ASSUMED: about nine in ten filers take the standard deduction (Tax Policy Center, tax year 2022) |
| What the payer does after payoff | invests the whole old payment plus the $500 | ASSUMED, and the fairest case for the payer |
| The loan | kept for the full 30 years: no sale, no refinance | ASSUMED |

## What it can't see

One loan size and one extra amount. The loan is held for the full 30 years, when most people move or refinance sooner. There is no emergency fund, job loss or forced sale, so the value of money you can reach is described in the video but not scored. An employer retirement match would beat both options. State taxes and your own tax bracket are left out, and so is mortgage insurance, which extra payments can remove early. The stock history is American, 1926–2022, and the future may pay less: with stocks 2 points a year weaker the breakeven is 7.2%. The spare $500 is never raised with inflation. Bonds, savings accounts and every other place the $500 could go are not tested. One side of the comparison is a guaranteed return and the other is a risky one, so "wins more often" is not "is better for you".

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
