# The AI Spending Trap: What Happens If the Math Doesn't Pay Back?

**You own this:** if you hold a plain S&P 500 index fund, about $33 of every $100 in it sits in seven companies, and most of them are either writing the AI cheques or cashing them.

This year four companies (Amazon, Alphabet, Microsoft and Meta) plan to spend about $730 billion on AI data centers, nearly double last year. The model asks one question: does AI revenue ever cover the yearly cost of the kit being bought? It plays out 2026 to 2030 20,000 times.

Think of a pizza shop that buys an oven. Each year the oven wears out a little, and you pay for gas, staff and a small profit for your trouble. That is the oven's yearly bill. If pizza sales cover it, the oven pays its way. Here the oven is a data center and the pizza is AI sales.

The twist: the money already spent is not the trap. The trap is that the budget grows every year and the finish line moves with it. Hold the budget flat and the odds roughly double.

## Run it

```
pip install -r requirements.txt && python sim.py
```

The random seed is fixed (`SEED = 21`), so you get the same numbers as the video. A run takes a few seconds.

## Hero numbers (run 21 Nov 2026, 20,000 runs)

| # | Result | Value |
|---|---|---|
| 1 | AI pays its own way by 2030 | **23 in 100** |
| 2 | Middle-run shortfall in 2028 | **$244B a year = $152 a month per US household** |
| 3 | Sam's $100,000 index fund held in 7 companies | **$33,200** |
| 4 | Chip-life dial: chips last 6 years vs 3 years | **42 in 100 → 19 in 100** |
| 5 | Twist: hold the budget flat at 2026's level | **23 → 50 in 100** |
| 6 | Sales growth doubled / halved | **80 / 4 in 100** |

Also used in the video: middle-run AI sales of about $386B against a yearly bill of about $636B in 2028; about $170B against $256B in 2026; and $730B ÷ 134 million households ≈ $5,450 each.

`results.txt` holds the full output of `python sim.py`.

## How it works

Yearly bill = wear on everything bought so far (chips wear out fast, buildings slowly) + running costs + a 10% return. "Pays its way" means AI revenue in a year is at least that bill. Each run draws its own spending path, chip life, running costs and sales growth from the ranges below, then checks every year from 2026 to 2030. The exact numbers bend when you change the guesses. The shape (the bill grows as fast as the sales) does not.

## Inputs

| Input | Value | Status |
|---|---|---|
| 2026 capital spending, four companies | $730B | SOURCED: company guidance midpoints after Q3 2026 earnings, via trackers |
| 2025 spending | $410B | SOURCED: tracker |
| 2024 spending | $250B | ASSUMED: my approximation |
| 2027 spending growth | +20% to +65% | ASSUMED: top end matches one bank's $1.2T forecast |
| 2028 spending growth, then flat | 0% to +25% | ASSUMED |
| Share of spending that is AI kit | 65% to 85% | ASSUMED |
| Chips and servers as a share of the kit | 58% | SOURCED: about $425B of 2026's $730B |
| Chip life | 2.5 to 6 years, most likely 4.5 | ASSUMED: accounts say 5 to 6, critics say about 3 |
| Building life | 20 years | ASSUMED |
| Running costs on top of wear | +30% to +60% | ASSUMED |
| Required return | 10% | ASSUMED |
| 2026 AI revenue | $120B to $220B | ASSUMED: no clean published figure exists |
| AI revenue growth | median 60% in 2027, cooling 15% to 45% a year | ASSUMED |
| Seven largest companies' weight in the S&P 500 | 33.2% | SOURCED: 21 Nov 2026 |
| US households | 134 million | SOURCED |

Cross-check: the model's 2026 yearly bill (about $256B) sits near one bank's roughly $300B break-even estimate. The model was not tuned to hit it.

## What it can't see

AI saving money inside these companies' own businesses. Their profits from everything else, which is why they can afford to be early for a long time. Every spender outside the four companies. And it leans on my own estimate of AI sales, because nobody publishes one clean figure. This is a payback stress test, not a share-price forecast: the answer depends most on sales growth (80 in 100 if doubled, 4 in 100 if halved).

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
