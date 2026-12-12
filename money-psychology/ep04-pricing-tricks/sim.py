"""
The Simulated Hours - 7 Psychological Pricing Tricks Quietly Draining You
20,000 simulated shoppers, 30 years each. Plain numpy, fixed seed.

Question: what do seven everyday pricing tricks cost a normal person over a
working life, once the extra spending is counted as money that could have
been invested instead? And how much do three boring rules win back?

All money is in today's dollars (inflation removed).
Effect sizes are ASSUMPTIONS (marked GUESS), set deliberately smaller than the
lab and field studies they are inspired by, because lab effects shrink in real life.
MODEL - NOT A FORECAST - NOT FINANCIAL ADVICE
"""
import numpy as np

SEED, N, YEARS = 2026, 20_000, 30
rng = np.random.default_rng(SEED)

# ---- the shopper ---------------------------------------------------------
# Yearly spending that is exposed to retail pricing (shopping, online orders,
# tickets, travel, delivery, plans and upgrades). Excludes rent, tax, savings.
# GUESS: median $22k, varies a lot between people. (US average total household
# spending is roughly $77k a year, BLS Consumer Expenditure Survey 2023.)
exposed = rng.lognormal(np.log(22_000), 0.40, N)

# How strongly each person reacts to tricks: 0 = immune, 1 = typical, 2 = very.
# Each person also has a different reaction to each trick.
person = rng.lognormal(0.0, 0.35, N)
def react(spread=0.45):
    return person * rng.lognormal(0.0, spread, N)

# ---- the seven tricks: extra dollars per year beyond what you'd have spent --
# Share-of-spending tricks: (typical extra share of exposed spending)
TRICKS = {}
TRICKS["charm price (.99)"]        = exposed * 0.010 * react()   # GUESS 1%
TRICKS["fake anchor ('was $200')"] = exposed * 0.025 * react()   # GUESS 2.5%
TRICKS["decoy / upgrade tier"]     = exposed * 0.020 * react()   # GUESS 2%
TRICKS["pay later / card"]         = exposed * 0.035 * react()   # GUESS 3.5%
# Free-shipping thresholds: ~30 online orders a year, 25% padded with ~$14 of extras
orders = rng.poisson(30, N)
TRICKS["'free' threshold"] = rng.binomial(orders, np.clip(0.25 * react(), 0, 1)) * 14.0
# Drip pricing: ~12% of exposed spend carries hidden fees (tickets, travel, delivery);
# seeing the fee only at checkout pushes ~8% extra spending there (GUESS; StubHub field
# test found ~21% more, we use well under half of that).
TRICKS["hidden fees (drip)"]      = exposed * 0.12 * 0.08 * react()
# Subscriptions you no longer use: monthly dollars of dead weight. GUESS median $25.
TRICKS["forgotten subscriptions"] = 12 * rng.lognormal(np.log(25), 0.7, N)

names = list(TRICKS)
yearly = np.column_stack([TRICKS[k] for k in names])         # (N, 7) $/yr, flat in real terms

# ---- the market (where the money could have gone instead) ----------------
REAL_RETURN_MEAN, REAL_RETURN_SD, FEE = 0.05, 0.16, 0.0005   # same as episode 1
market = rng.normal(REAL_RETURN_MEAN, REAL_RETURN_SD, (N, YEARS)) - FEE
growth_to_end = np.flip(np.cumprod(np.flip(1 + market, 1), 1), 1)   # $1 invested in year t -> year 30
grow = growth_to_end.sum(1)                                     # $1 per year for 30 years -> year 30

def invested(per_year):
    return per_year * grow

total_yearly = yearly.sum(1)
total_cost = invested(total_yearly)

# ---- the three boring rules -----------------------------------------------
# GUESSES: how much of each leak each rule removes
#  A) one subscription audit a year            -> forgotten subs -80%
#  B) compare all-in price, ignore the "was" -> anchor -60%, decoy -50%, drip -70%, threshold -60%
#  C) 48-hour wait on anything non-essential, pay in full -> pay-later/card -50%, anchor -20% more
CUT = {"forgotten subscriptions": 0.80, "fake anchor ('was $200')": 0.68,
       "decoy / upgrade tier": 0.50, "hidden fees (drip)": 0.70,
       "'free' threshold": 0.60, "pay later / card": 0.50, "charm price (.99)": 0.0}
kept = np.column_stack([TRICKS[k] * (1 - CUT[k]) for k in names]).sum(1)
saved_by_rules = invested(total_yearly - kept)

# ---- results ---------------------------------------------------------------
r = lambda x, d=-3: round(float(x), d)
print("median extra spending per year:", r(np.median(total_yearly), -2))
print("  per month:", r(np.median(total_yearly) / 12, 0))
print("median 30-yr cost if invested instead:", r(np.median(total_cost)))
print("  p10 / p90:", r(np.percentile(total_cost, 10)), "/", r(np.percentile(total_cost, 90)))
print("share of shoppers losing > $100k:", round((total_cost > 100_000).mean() * 100, 1), "%")
print("share losing > $250k:", round((total_cost > 250_000).mean() * 100, 1), "%")
print("raw dollars (not invested) over 30 yrs, median:", r(np.median(total_yearly) * 30))
print()
print("per-trick median 30-yr invested cost:")
for i, k in enumerate(names):
    c = invested(yearly[:, i])
    print(f"  {k:28s} {r(np.median(c)):>10,.0f}   /yr {r(np.median(yearly[:, i]), 0):>7,.0f}")
share = np.median(yearly / total_yearly[:, None], 0)
print("biggest single trick for the median shopper:", names[int(np.argmax(share))])
print("pay-later + anchor + decoy share of total (median):",
      round(float(np.median((yearly[:, [1, 2, 3]].sum(1)) / total_yearly)) * 100, 1), "%")
print()
print("three rules win back (median, invested):", r(np.median(saved_by_rules)))
print("  as share of the leak:", round(float(np.median((total_yearly - kept) / total_yearly)) * 100, 1), "%")
print("  yearly dollars won back:", r(np.median(total_yearly - kept), -2))
# heavy reactors vs light reactors (top vs bottom fifth of 'person')
hi, lo = person > np.percentile(person, 80), person < np.percentile(person, 20)
print("top-fifth reactors median cost:", r(np.median(total_cost[hi])),
      " bottom-fifth:", r(np.median(total_cost[lo])))
