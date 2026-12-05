# Episode 09 · Your S&P 500 Index Fund Isn't Diversified Anymore

**You own this:** if your 401(k) picked your fund for you, the biggest thing in it is very likely a US stock index weighted by company size, and about 39 cents of every dollar in that index sits in ten companies.

The market has been this top-heavy three times before: 1929, 1973 (the Nifty Fifty) and 2000. Put $100,000 into the index at one of those peaks. What do the next ten years do to it, and does holding the same companies in equal shares change the answer? The ten years after each peak are cut into one-year pieces and reshuffled into 20,000 new decades. Each decade runs the same $100,000 two ways: weighted by company size (how an S&P 500 fund works) and with every company the same share (equal weight). Inflation and fund fees are taken out, dividends are left in.

## Run it

```
pip install -r requirements.txt && python sim.py
```

`python sim.py v` also prints what really happened after each peak and every stress test from the video. `python sim.py v x` also writes `chart-data.csv`, the month-by-month percentiles behind the charts. The random seed is fixed (`SEED = 20261122`), so you get the same numbers as the video. The `v` run takes under a minute.

## Hero numbers (run 22 Nov 2026)

| # | Result | Value |
|---|---|---|
| 1 | The index fund is worth less after ten years than the day it was bought | **65 of 100** futures; middle run **$75K** from $100K (one in ten above $206K, one in ten below $27K) |
| 2 | Equal weight against the index fund | ahead in **86 of 100**, by **$14K** in the middle run; the middle equal-weight run ends at **$90K** |
| 3 | Twist: equal weight is not a rescue | it still loses money in **55 of 100**, and the worst drop on the way is **−64%** against the index fund's **−62%** |
| 4 | Keep paying in $500 a month | pays in **$160K**, middle run ends at **$130K**, behind what was paid in, in **63 of 100**. Over twenty years: pays in $220K, ends at **$328K**, behind in **29 of 100** |
| 5 | Stress tests | next decade like the last one: index fund **$265K**, equal weight **$38K behind**, ahead in only **5 of 100** · any decade since 1926: index fund loses in **14 of 100**, equal weight ahead in 54 · gap stretched to today's top-heaviness: index fund loses in **70 of 100** |

Also in the video: what really happened to $100,000 in the index ten years after each peak, after inflation: $71K (1929), $79K (1973), $73K (2000) · years until the balance was back above its start for good: 13.3 against 11.6 after 2000, 20.1 against 14.8 after 1929.

Not in the video: equal weight ten years after each peak: $76K, $97K, $98K · twenty years after each peak the index fund stood at $98K, $241K and $172K · equal weight's middle run when the saver keeps paying in: $151K · three other random seeds give 64–65 of 100, 86 of 100 and about $14K, so the hero numbers do not move · 6-, 24- and 60-month blocks give 65, 65 and 69 of 100.

`results.txt` holds the full output of `python sim.py v`.

## How it works

Each run builds a ten-year future out of 12-month blocks taken from the ten years after the three peaks (decades starting September 1929, January 1973 and April 2000). A block can start on any month and wraps round inside its own decade, and each month keeps its size-weighted return, its equal-weighted return and its inflation together. The two funds are then run through the same months, so the only difference between them is how the companies are weighted.

## Inputs

| Input | Value | Status |
|---|---|---|
| The index fund | Largest US companies, weighted by size | SOURCED, as a stand-in: Ken French Data Library, "Portfolios Formed on Size", the top 30% of companies by NYSE size cut-offs, value-weighted (CRSP data). 194 companies in 1929, 418 in 1973, 655 in 2000. The S&P 500 itself only starts in 1957 |
| Equal weight | The same companies, each the same share, rebalanced monthly | SOURCED, as a stand-in: same table, equal-weighted. The S&P 500 Equal Weight Index only starts in 1990 and rebalances quarterly |
| Where the data file came from | `data/largecap_cap_vs_equal_monthly.csv`, July 1926 to August 2023 | SOURCED from copies of the French tables on GitHub, **not yet re-pulled from the Data Library itself**: `fernando-duarte/ERP` (both weightings to Nov 2021), `a91quaini/reproduceTFRP` (size-weighted to Jan 2024), `Castoria21/Capstone` (equal-weighted to Aug 2024). The `vintage` column says which copy each row is from |
| Inflation | Monthly CPI | SOURCED: Shiller data, from github.com/datasets/s-and-p-500 |
| The three peaks | Decades starting Sep 1929, Jan 1973, Apr 2000 | ASSUMED: chosen with hindsight as the last three times the market was this top-heavy |
| Fund fees | 0.03% a year for the index fund, 0.20% for equal weight | SOURCED: Vanguard S&P 500 ETF and Invesco S&P 500 Equal Weight ETF, 2026 |
| Reshuffling | 12-month blocks | ASSUMED |
| The saver | $100,000 today; $500 a month in the "keeps paying in" test | ASSUMED: round numbers |
| "The last ten years" | Sep 2013 to Aug 2023 | ASSUMED: where the data ends. It leaves out 2024 and 2025, when the giants pulled further ahead, so this test is kind to equal weight |
| Top-ten share of the S&P 500 | 39% today, 27% at the 2000 peak | SOURCED: S&P Dow Jones Indices figures as reported (39.1% on 30 Sep 2026; about 39% on 31 Oct 2026); Goldman Sachs figure as reported for 2000 |
| "Stretched to today" | Monthly gap between the two funds × 1.44 (39% ÷ 27%) | ASSUMED: that the gap grows in step with top-heaviness |

## What it can't see

Only three peaks, each chosen with hindsight; no test can say whether today is a fourth. The result leans most on that choice: draw from any decade since 1926 instead and the index fund loses money in only 14 of 100. Both funds are stand-ins from a research database, not the S&P 500 or its equal-weight index. Equal weight is rebalanced monthly here with no trading cost beyond the 0.20% fee. The data ends in August 2023, so the A.I. run of 2024 and 2025 is not in it. Today's top ten are a bigger share of the index than at any of the three peaks, and the "stretched" test for that is an assumption. There are no bonds and no foreign stocks, though a real target-date fund holds both. There are no taxes, which matter if you switch funds outside a retirement account. Company profits are not in the model; it only knows how prices moved. Monthly data hides the worst days.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
