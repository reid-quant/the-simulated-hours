# Episode 04 · 7 Psychological Pricing Tricks Quietly Draining You

**You own this:** you don't have to stop shopping. Three boring checkout rules win back more than half of what the tricks take.

20,000 simulated shoppers, 30 years each. Every shopper has a yearly spend that meets retail pricing (shopping, online orders, tickets, travel, delivery, plans; median $22,000, no rent or tax), a personal tendency to react to tricks, and a separate reaction to each trick. Every extra dollar a trick causes is counted, then valued as if it had been invested instead. All money is in today's dollars.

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
| 1 | Extra spending from the seven tricks (median) | **$239 a month** ($2,900 a year) |
| 2 | That money invested instead, over 30 years (median) | **$168K** (10th–90th percentile $66K–$454K; $86K without growth) |
| 3 | Shoppers losing more than $100K / $250K | **75.8%** / **30.2%** |
| 4 | Biggest single trick: cards and pay-later | **$45K** |
| 5 | Three boring rules win back (median) | **$93K**, 55% of the leak |

Per trick, 30-year invested cost (median): charm pricing $13K · fake "was" anchor $32K · decoy and upgrade tiers $26K · cards and pay-later $45K · "free" shipping thresholds $6K · hidden fees at checkout $12K · forgotten subscriptions $18K.

## Inputs

**The effect sizes are guesses.** They are marked GUESS in the code and set well below the study effects they are based on, because lab effects shrink in real life.

| Trick | Extra spending | Based on |
|---|---|---|
| Charm pricing (.99) | +1% of exposed spend | Anderson & Simester 2003; Thomas & Morwitz 2005 |
| Fake anchor ("was $200") | +2.5% | Ariely, Loewenstein & Prelec 2003 |
| Decoy / upgrade tier | +2% | Huber, Payne & Puto 1982 |
| Cards and pay-later | +3.5% | Prelec & Simester 2001 |
| "Free" shipping threshold | ~25% of ~30 orders a year padded by $14 | Shampanier, Mazar & Ariely 2007 |
| Hidden fees at checkout | +8% on the ~12% of spend that carries fees | Blake et al. 2021 (StubHub found ~21%) |
| Forgotten subscriptions | ~$25 a month | DellaVigna & Malmendier 2006 |
| Where the money could have gone | 5% real a year, 16% spread, 0.05% fee | ASSUMED, same as Episode 01 |

The three rules (yearly subscription check, compare final totals and ignore the "was", wait 48 hours and pay in full) cut each leak by 50–80% and do nothing for charm pricing. Those cuts are also guesses (`CUT` in `sim.py`).

## Studies in the video

- Tversky, A. & Kahneman, D. (1981). The Framing of Decisions and the Psychology of Choice. *Science*.
- Anderson, E. & Simester, D. (2003). Effects of $9 Price Endings on Retail Sales: Evidence from Field Experiments. *Quantitative Marketing and Economics*.
- Thomas, M. & Morwitz, V. (2005). Penny Wise and Pound Foolish: The Left-Digit Effect in Price Cognition. *Journal of Consumer Research*.
- Ariely, D., Loewenstein, G. & Prelec, D. (2003). "Coherent Arbitrariness": Stable Demand Curves Without Stable Preferences. *Quarterly Journal of Economics*.
- Huber, J., Payne, J. & Puto, C. (1982). Adding Asymmetrically Dominated Alternatives. *Journal of Consumer Research*.
- Ariely, D. (2008). *Predictably Irrational*. HarperCollins.
- Shampanier, K., Mazar, N. & Ariely, D. (2007). Zero as a Special Price: The True Value of Free Products. *Marketing Science*.
- Blake, T., Moshary, S., Sweeney, K. & Tadelis, S. (2021). Price Salience and Product Choice. *Marketing Science*.
- DellaVigna, S. & Malmendier, U. (2006). Paying Not to Go to the Gym. *American Economic Review*.
- Prelec, D. & Simester, D. (2001). Always Leave Home Without It: A Further Investigation of the Credit-Card Effect on Willingness to Pay. *Marketing Letters*.

## What it can't see

Every effect size is a guess, so treat the dollar totals as "about this big", not as measured. Spending stays flat in real terms for 30 years. Some "trick" spending buys things people are glad they bought; the model counts all of it as a leak. Market returns are a simple bell curve, not history.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
