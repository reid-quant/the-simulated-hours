"""
The Simulated Hours - Why Loyal Employees Quietly Lose $350,000
20,000 simulated 40-year careers (age 25 to 65): a loyal stayer who never
leaves their first employer vs a mover who changes employer about every
three years in the first fifteen years, then settles down.
Plain numpy, fixed seed. All money in today's dollars (inflation removed).
MODEL - NOT A FORECAST - NOT FINANCIAL ADVICE

Calibration (see README.md for sources):
- Stayer raise: Atlanta Fed Wage Growth Tracker, job stayers, 1997-2025
  December average ~3.6% nominal -> ~1.0% real on average, higher early in a
  career, flatter later.
- Switch premium: switchers beat stayers by ~0.7 pts/yr in the Atlanta Fed
  series (broad definition) and by ~2.5 pts in ADP Pay Insights (July 2026,
  7.0% vs 4.4%). We use +3 pts on average with a wide spread, so about a
  third of switches are worse than staying.
- Switching is not free here: search gaps, lost employer match in the first
  year, and higher layoff risk while you are the new hire.
"""
import numpy as np

SEED, N, YEARS = 2026, 20_000, 40
rng = np.random.default_rng(SEED)

START_PAY = 55_000
SAVE_RATE, MATCH = 0.10, 0.04            # employee saves 10%, employer matches 4%
REAL_RETURN_MEAN, REAL_RETURN_SD = 0.05, 0.16

# raise schedule: real raise falls from ~2.2% at 25 to ~0% by 65 (age-earnings curve)
base_raise = np.linspace(0.022, 0.0, YEARS)
RAISE_SD = 0.025
PROMO_PROB, PROMO_SIZE = 0.06, 0.10

SWITCH_EVERY = 3                         # mover changes employer roughly every 3 years...
SWITCH_UNTIL = 15                        # ...but only in the first 15 years (Topel & Ward: careers settle)
SWITCH_PREMIUM_MEAN, SWITCH_PREMIUM_SD = 0.03, 0.07
GAP_PROB, GAP_SHARE = 0.25, 2 / 12       # 1 in 4 switches has ~2 unpaid months
LAYOFF_STAYER, LAYOFF_NEWHIRE = 0.025, 0.05
LAYOFF_PAY_LOSS = 0.35                    # a layoff costs ~4 months of pay
LAYOFF_PAY_CUT = 0.05                     # and the next job pays ~5% less

# ---- shared world: same markets, same raise luck, same promotions ----
market = rng.normal(REAL_RETURN_MEAN, REAL_RETURN_SD, (N, YEARS))
raise_shock = rng.normal(0, RAISE_SD, (N, YEARS))
promo = rng.random((N, YEARS)) < PROMO_PROB
layoff_u = rng.random((N, YEARS))
premium = rng.normal(SWITCH_PREMIUM_MEAN, SWITCH_PREMIUM_SD, (N, YEARS))
gap_u = rng.random((N, YEARS))
# switch years: every ~3 years with a little jitter (2-4 years)
switch = np.zeros((N, YEARS), bool)
for i in range(N):
    t = rng.integers(2, 5)
    while t < YEARS:
        switch[i, t] = True
        t += rng.integers(2, 5)

def career(mover, premium_shift=0.0, switch_until=SWITCH_UNTIL, careful=False,
           bank_raise=0.0, ref_cash=None):
    """careful = new job lined up before resigning (no unpaid gap) and a signing
    bonus that replaces the lost first-year match.
    bank_raise = share of pay above the stayer's (ref_cash) that is saved too."""
    pay = np.full(N, START_PAY, float)
    wealth = np.zeros(N)
    earned = np.zeros(N)
    pay_path = np.zeros((N, YEARS))
    wealth_path = np.zeros((N, YEARS))
    tenure = np.zeros(N)
    cash_path = np.zeros((N, YEARS))
    for t in range(YEARS):
        sw = switch[:, t] & (t < switch_until) if mover else np.zeros(N, bool)
        growth = base_raise[t] + raise_shock[:, t] + np.where(promo[:, t], PROMO_SIZE, 0.0)
        growth = growth + np.where(sw, premium[:, t] + premium_shift, 0.0)
        pay = pay * (1 + growth)
        tenure = np.where(sw, 0, tenure + 1)
        cash = pay.copy()
        if not careful:
            cash -= np.where(sw & (gap_u[:, t] < GAP_PROB), pay * GAP_SHARE, 0.0)
        p_lay = np.where(tenure <= 1, LAYOFF_NEWHIRE, LAYOFF_STAYER) if mover else LAYOFF_STAYER
        laid = layoff_u[:, t] < p_lay
        cash -= np.where(laid, pay * LAYOFF_PAY_LOSS, 0.0)
        pay = np.where(laid, pay * (1 - LAYOFF_PAY_CUT), pay)
        match = np.where((tenure == 0) & (not careful), 0.0, MATCH) * cash   # no match in year one at a new firm
        extra = bank_raise * np.maximum(cash - ref_cash[:, t], 0.0) if ref_cash is not None else 0.0
        wealth = (wealth + SAVE_RATE * cash + match + extra) * (1 + market[:, t])
        cash_path[:, t] = cash
        earned += cash
        pay_path[:, t] = pay
        wealth_path[:, t] = wealth
    career.cash = cash_path
    return earned, pay_path, wealth_path

S_earned, S_pay, S_wealth = career(mover=False)
S_cash = career.cash
M_earned, M_pay, M_wealth = career(mover=True)
M_cash = career.cash

gap_pay = M_earned - S_earned
gap_wealth = M_wealth[:, -1] - S_wealth[:, -1]
r = lambda x, d=-3: round(float(x), d)

print("median lifetime pay        stayer:", r(np.median(S_earned), -4), " mover:", r(np.median(M_earned), -4))
print("median lifetime pay gap (mover - stayer):", r(np.median(gap_pay), -4))
print("mean lifetime pay gap:", r(gap_pay.mean(), -4))
print("median wealth at 65        stayer:", r(np.median(S_wealth[:, -1]), -4), " mover:", r(np.median(M_wealth[:, -1]), -4))
print("median wealth gap at 65:", r(np.median(gap_wealth), -4))
print("total cost to stayer (pay gap + wealth gap, median of sum):", r(np.median(gap_pay + gap_wealth), -4))
print("share of careers where mover earns more:", round((gap_pay > 0).mean() * 100, 1), "%")
print("share where mover ends with more wealth:", round((gap_wealth > 0).mean() * 100, 1), "%")
print("median pay at 40 (yr 15)   stayer:", r(np.median(S_pay[:, 14])), " mover:", r(np.median(M_pay[:, 14])))
print("median pay at 65           stayer:", r(np.median(S_pay[:, -1])), " mover:", r(np.median(M_pay[:, -1])))
print("pay gap at 40 as % of stayer pay:", round((np.median(M_pay[:, 14]) / np.median(S_pay[:, 14]) - 1) * 100, 1), "%")
print("median number of switches:", np.median(switch[:, :SWITCH_UNTIL].sum(1)))
print("share of single switches that paid less than staying:", round((premium[switch[:, :SWITCH_UNTIL].nonzero()[0], switch[:, :SWITCH_UNTIL].nonzero()[1]] < 0).mean() * 100, 1), "%")
print("share of movers with at least one losing switch:", round(((premium < 0) & switch & (np.arange(YEARS) < SWITCH_UNTIL)).any(1).mean() * 100, 1), "%")
# gap in the first year alone vs the gap built by year 30 (the loss is invisible year to year)
print("median pay gap in year 4 (first switch window):", r(np.median(M_pay[:, 3] - S_pay[:, 3]), -2))
for q in (10, 50, 90):
    print(f"p{q} lifetime pay gap:", r(np.percentile(gap_pay, q), -4))

# stress tests
for shift, label in ((-0.02, "weak market: premium +1 pt"), (-0.03, "no premium at all"), (0.02, "hot market: premium +5 pts")):
    e, _, w = career(mover=True, premium_shift=shift)
    print(f"{label:28s} pay gap: {r(np.median(e - S_earned), -4):>10}  wealth gap: {r(np.median(w[:, -1] - S_wealth[:, -1]), -4)}")
# timing: what if the mover only switches in the first 6 years (two moves)?
e6, _, w6 = career(mover=True, switch_until=7)
print("two early moves only (first 6 yrs) pay gap:", r(np.median(e6 - S_earned), -4), " wealth gap:", r(np.median(w6[:, -1] - S_wealth[:, -1]), -4))
# what if the mover keeps switching all 30 years?
e30, _, w30 = career(mover=True, switch_until=YEARS)
print("never stops switching (40 yrs)  pay gap:", r(np.median(e30 - S_earned), -4))
# careful mover: job lined up first, signing bonus covers the lost match
ec, _, wc = career(mover=True, careful=True)
print("careful mover   pay gap:", r(np.median(ec - S_earned), -4), " wealth gap:", r(np.median(wc[:, -1] - S_wealth[:, -1]), -4))
# careful mover who also banks half of the extra pay
eb, _, wb = career(mover=True, careful=True, bank_raise=0.5, ref_cash=S_cash)
print("careful mover + banks half the bump  wealth at 65:", r(np.median(wb[:, -1]), -4), " gap:", r(np.median(wb[:, -1] - S_wealth[:, -1]), -4),
      " richer in", round((wb[:, -1] > S_wealth[:, -1]).mean() * 100, 1), "% of careers")
# lifetime pay gap by age: when does the loss become visible?
cum = np.cumsum(M_cash - S_cash, axis=1)
for age_idx in (4, 9, 14, 24, 39):
    print(f"cumulative pay gap by age {25 + age_idx + 1}:", r(np.median(cum[:, age_idx]), -3))
# raise needed for a stayer to match: extra % per year on every stayer raise
for extra in (0.005, 0.0075, 0.01):
    old = base_raise.copy(); base_raise[:] = old + extra
    ek, _, wk = career(mover=False)
    base_raise[:] = old
    print(f"stayer with +{extra*100:.2f} pts on every raise: lifetime pay vs mover:", r(np.median(ek - M_earned), -4))
# same gap in future (nominal) dollars, if inflation runs 2.5% a year
INFL = 0.025
nominal_gap = ((M_cash - S_cash) * (1 + INFL) ** np.arange(1, YEARS + 1)).sum(1)
print("lifetime pay gap in future dollars at 2.5% inflation (median):", r(np.median(nominal_gap), -4))
# break-even: how much bigger must every stayer raise be to match the mover's lifetime pay?
lo, hi = 0.0, 0.01
for _ in range(20):
    mid = (lo + hi) / 2
    old = base_raise.copy(); base_raise[:] = old + mid
    ek, _, _ = career(mover=False)
    base_raise[:] = old
    lo, hi = (mid, hi) if np.median(ek - M_earned) < 0 else (lo, mid)
print(f"break-even extra raise for the stayer: {mid*100:.2f} pts a year")
