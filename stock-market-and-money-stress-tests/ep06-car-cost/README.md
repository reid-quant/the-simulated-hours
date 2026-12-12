# Episode 06 · How One $50,000 Car Costs You $400,000

**You own this:** if you have a car payment, you are already one of these three drivers, and about $177 a month decides which of them retires half a million dollars ahead.

Three people get the same car money every year from age 25 to 65. Dana buys a new $50,000 car on a loan and trades it in every five years. Sterling leases a new car, three years at a time, forever. Sam buys a five-year-old car and drives it until it dies. Every year each of them gets the same car budget (whatever the most expensive driver spends that year), and whatever their car doesn't eat goes into a broad index fund. At 65 we compare what each one has: the fund after tax, plus the car they own. The 40 years of markets are replayed 20,000 times from real US history.

## Run it

```
pip install -r requirements.txt && python sim.py
```

`python sim.py v` also prints every stress test from the video. The random seed is fixed (`SEED = 20261122`), so you get the same numbers as the video. A full run takes a few seconds.

## Hero numbers (run 22 Nov 2026)

| # | Result | Value |
|---|---|---|
| 1 | Used-until-it-dies beats new-every-5 at 65, middle run | **$508K** ($400K or more in **62 of 100** futures; Sam ahead in 100 of 100) |
| 2 | Lease-forever finishes behind the used driver | **$645K** |
| 3 | What new-every-5 costs over used, in everyday dollars | **$177 a month** on average |
| 4 | Twist: the same new car, kept 15 years instead of 5 | **+$398K** over the every-5 driver, only $98K behind the used driver |
| 5 | Stress tests | old-car repairs +50% → lead **$197K** · repairs doubled → Sam ahead in only **21 of 100** · stocks 4 points a year weaker → $166K · used car dead at 12 → $187K · Sam invests half → $247K · Sam spends it all → −$14K |

One new car at 25 and then used cars for life costs about $147K by 65. The $400,000 is the habit, not one car.

`results.txt` holds the full output of `python sim.py v`.

## How it works

Each run builds a 40-year future out of real US years from 1976 to 2022, taken in five-year blocks so each year's stock return stays next to that year's inflation. Car prices rise with inflation. Every year the model adds up each driver's real cost (loan or lease payments, insurance, maintenance, big repairs, and the next car when it's due), and the money not spent on the car goes into the fund.

## Inputs

| Input | Value | Status |
|---|---|---|
| New car price | $50,000 | SOURCED: Kelley Blue Book average transaction price, Oct 2026 ($51,109), rounded |
| 5-year depreciation | 41.8% | SOURCED: iSeeCars 2026 study |
| New-car loan | 7.0% APR, 60 months | SOURCED rate: Edmunds Q3 2026. ASSUMED term (real average is 70.5 months) |
| Used-car loan | 10.6% APR, 60 months, first car only | SOURCED rate: Edmunds Q3 2026. ASSUMED: later used cars paid in cash |
| Lease | $617 a month, 3 years, $3,000 at signing | SOURCED payment: Experian Q2 2026 (as reported). ASSUMED amount at signing |
| Insurance | $2,098 a year new, $1,680 older car | SOURCED new: AAA Your Driving Costs 2026. ASSUMED 20% older-car discount |
| Maintenance and repairs | $1,760 a year (ages 1–5) → $2,400 (6–10) → $3,300 (11–15) → $4,000 (16+) | SOURCED ages 1–5: AAA 2026. ASSUMED older steps |
| Big repair | 10% chance a year after age 10, $4,500 | ASSUMED |
| Used car's life | dies at a random age, 13 to 18 | ASSUMED (average US vehicle age is 12.8 years, S&P Global Mobility 2025) |
| Trade-in / tax and fees | 10% under retail / 7% | ASSUMED |
| Old-car value after age 5 | keeps 88% a year | ASSUMED |
| Index fund fee / tax on gains at 65 | 0.05% / 15% | ASSUMED |
| Stock prices, dividends, inflation | Shiller monthly S&P 500 data | SOURCED: `data/shiller_sp500_monthly.csv`, a copy of github.com/datasets/s-and-p-500 taken 21 Nov 2026 |

## What it can't see

National averages only, and one $50,000 car for everyone, so there's no cheaper-car option. Fuel, parking and registration are left out because they're the same for all three. Loan rates, lease prices and car prices stay at today's levels in real terms for 40 years. The older-car repair curve and the car's lifespan are my guesses, and the result flips if repairs are double what I assumed. 1976–2022 was a strong stretch for stocks. There's no tax along the way, only 15% on fund gains at 65. Dana's loan is 60 months, while real buyers average 70.5 and many roll what they still owe into the next loan, which this model doesn't penalise. And it gives no credit for newer safety features, reliability, or simply liking a new car.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
