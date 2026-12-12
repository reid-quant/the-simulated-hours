"""
The Simulated Hours - Episode 10: The 4% Retirement Rule Breaks in 2026.

One retiree, age 65, $1,000,000, 60% stocks / 40% government bonds, rebalanced
every year. Each year they take out a fixed slice of the STARTING pot (3%, 4%
or 5%), raised with inflation, for 30 years (to age 95). A run "fails" if the
pot hits zero before 95.

50,000 runs per test. Four lenses, each one added on top of the last:
  HISTORY  : real US years since 1926, reshuffled in 5-year blocks. This is the
             world the 4% rule was fitted to.
  START    : the same, but the first 10 years start from today's prices.
             Stocks: the 10-year return that today's CAPE has gone with in the
             past (a regression on Shiller's data, computed below).
             Bonds: today's 10-year real yield instead of the historical average.
  HEALTH   : START, plus a slice of the budget that rises faster than inflation.
  CRASH    : the HEALTH runs whose first five years of stocks were the worst
             fifth of all runs (sequence-of-returns risk).
Then two more: the crash runs played backwards (same returns, crash at the end),
and a pay cut while the pot is down.

Data: data/shiller_sp500_monthly.csv, a copy of github.com/datasets/s-and-p-500
data/data.csv (Shiller price, dividend, CPI, 10-year yield, CAPE). The copy's
inflation figures stop in December 2022, so the history is 1926-2022.

Usage:  python sim.py        hero numbers
        python sim.py v      hero numbers plus every stress test
"""
import csv
import os
import sys
import numpy as np

# ---------------- inputs (as of 22 Nov 2026) ----------------
START_POT     = 1_000_000
RATES         = (0.03, 0.04, 0.05)
STOCK_SHARE   = 0.60
FEE           = 0.001      # fund costs per year (assumption)
YEARS         = 30         # age 65 to 95
RETIRE_AGE    = 65
CAPE_NOW      = 40.3       # Shiller CAPE, CFA Institute blog, 18 Nov 2026
REAL_YIELD_NOW = 0.026     # 10-year real Treasury yield, 30 Oct 2026
TILT_YEARS    = 10         # how long today's starting prices shape returns (assumption)
HEALTH_SHARE  = 0.15       # share of a retiree's budget that is health care (assumption)
HEALTH_EXTRA  = 0.02       # how much faster than inflation it rises per year (assumption)
CRASH_SHARE   = 0.20       # "crash" = worst fifth of first-five-year stock returns
GUARD_LINE    = 0.80       # the pay cut applies while the pot is under 80% of where it started
N_RUNS        = 50_000
BLOCK         = 5
SEED          = 20261122
FIRST_YEAR    = 1926
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "shiller_sp500_monthly.csv")


def load_history(path):
    """Yearly real returns: stocks (price + dividend), 10-year bonds, plus year-end CAPE."""
    dec = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["Date"][5:7] == "12" and float(r["Consumer Price Index"]) > 0:
                dec[int(r["Date"][:4])] = (float(r["SP500"]), float(r["Dividend"]),
                                           float(r["Consumer Price Index"]),
                                           float(r["Long Interest Rate"]) / 100, float(r["PE10"]))
    last = max(dec)
    years, stock, bond, cape = [], [], [], []
    for y in range(FIRST_YEAR, last + 1):
        p0, _, c0, y0, cape0 = dec[y - 1]
        p1, d1, c1, y1, _ = dec[y]
        infl = c1 / c0
        s = (p1 + d1) / p0 / infl - 1
        # a 10-year bond bought at par at yield y0, sold a year later as a 9-year bond at y1
        price = y0 * (1 - (1 + y1) ** -9) / y1 + (1 + y1) ** -9 if y1 > 0 else 1 + 9 * y0
        b = (y0 + price) / infl - 1
        years.append(y); stock.append(s); bond.append(b); cape.append(cape0)
    return np.array(years), np.array(stock), np.array(bond), np.array(cape)


def cape_forecast(stock, cape):
    """10-year real stock return that a starting CAPE has gone with (log regression)."""
    logr = np.log1p(stock)
    xs, ys = [], []
    for i in range(len(stock) - 10 + 1):
        xs.append(np.log(cape[i])); ys.append(logr[i:i + 10].mean())
    xs, ys = np.array(xs), np.array(ys)
    slope, icept = np.polyfit(xs, ys, 1)
    r2 = np.corrcoef(xs, ys)[0, 1] ** 2
    return float(np.expm1(icept + slope * np.log(CAPE_NOW))), float(r2), len(xs)


def draw(stock, bond, n, rng):
    T = len(stock)
    nb = -(-YEARS // BLOCK)
    starts = rng.integers(0, T, size=(n, nb))
    idx = ((starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % T).reshape(n, -1)[:, :YEARS]
    return stock[idx], bond[idx]


def run(s, b, rate, health=False, guard=None, spend_scale=None):
    """Returns (end pot, year the pot ran out or 0, total real dollars taken out)."""
    n = s.shape[0]
    pot = np.full(n, float(START_POT))
    out_year = np.zeros(n, dtype=int)
    base = rate * START_POT
    spend = np.full(n, base)
    taken = np.zeros(n)
    for t in range(YEARS):
        want = spend.copy()
        if health:                                   # health slice outruns inflation
            want = spend * (1 - HEALTH_SHARE + HEALTH_SHARE * (1 + HEALTH_EXTRA) ** t)
        if spend_scale is not None:
            want = want * spend_scale[t]
        alive = out_year == 0
        short = alive & (pot < want)
        out_year[short] = t + 1                      # ran out during year t+1 of retirement
        take = np.where(alive, np.minimum(pot, want), 0.0)
        taken += take
        pot = pot - take
        growth = STOCK_SHARE * s[:, t] + (1 - STOCK_SHARE) * b[:, t] - FEE
        pot = pot * (1 + growth)
        if guard:                                    # a pay cut while the pot is under $800K
            spend = np.where(pot < START_POT * GUARD_LINE, base * (1 - guard), base)
    return pot, out_year, taken


def fails(out_year):
    return 100 * np.mean(out_year > 0)


def money(x):
    return f"${x:,.0f}"


def build(stock, bond, n=N_RUNS, seed=SEED, cape_ret=None, real_yield=REAL_YIELD_NOW,
          stock_extra=0.0, bond_extra=0.0):
    """Draw the reshuffled history and the 2026-start version of the same runs."""
    rng = np.random.default_rng(seed)
    s, b = draw(stock, bond, n, rng)
    hist_s = np.expm1(np.log1p(stock).mean())
    hist_b = np.expm1(np.log1p(bond).mean())
    s2, b2 = s.copy(), b.copy()
    k_s = (1 + cape_ret + stock_extra) / (1 + hist_s)
    k_b = (1 + real_yield + bond_extra) / (1 + hist_b)
    s2[:, :TILT_YEARS] = (1 + s[:, :TILT_YEARS]) * k_s - 1
    b2[:, :TILT_YEARS] = (1 + b[:, :TILT_YEARS]) * k_b - 1
    return s, b, s2, b2, hist_s, hist_b


if __name__ == "__main__":
    years, stock, bond, cape = load_history(DATA)
    verbose = "v" in sys.argv[1:]
    cape_ret, r2, n_obs = cape_forecast(stock, cape)
    s, b, s2, b2, hist_s, hist_b = build(stock, bond, cape_ret=cape_ret)

    first5 = np.prod(1 + s2[:, :5], axis=1)
    crash = first5 <= np.quantile(first5, CRASH_SHARE)

    res = {}
    for r in RATES:
        res[r] = {
            "hist": run(s, b, r),
            "start": run(s2, b2, r),
            "health": run(s2, b2, r, health=True),
        }

    print(f"HERO NUMBERS ({N_RUNS:,} runs, $1M at 65, 60/40, 30 years, today's dollars)")
    print(f"history {years[0]}-{years[-1]}: stocks {hist_s:.1%} a year after inflation, bonds {hist_b:.1%}")
    print(f"today's CAPE {CAPE_NOW} has gone with {cape_ret:.1%} a year from stocks over the next 10 years "
          f"(R2 {r2:.2f}, {n_obs} starting years); bonds start at a {REAL_YIELD_NOW:.1%} real yield")
    for r in RATES:
        h, st, he = (res[r][k][1] for k in ("hist", "start", "health"))
        print(f"{r:.0%} rule (${r*START_POT/12:,.0f} a month): runs out before 95 in "
              f"{fails(h):.0f} of 100 on history | {fails(st):.0f} from today's prices | "
              f"{fails(he):.0f} with health costs | {fails(he[crash]):.0f} if the first five years are a crash")
    he4 = res[0.04]["health"][1]
    bad = he4[crash & (he4 > 0)]
    print(f"4% rule, crash in years 1-5, when it runs out: median age {RETIRE_AGE + np.median(bad):.0f}, "
          f"one in ten by age {RETIRE_AGE + np.percentile(bad, 10):.0f}")
    he5 = res[0.05]["health"][1]
    bad5 = he5[crash & (he5 > 0)]
    print(f"5% rule, crash in years 1-5: runs out in {fails(he5[crash]):.0f} of 100, median age "
          f"{RETIRE_AGE + np.median(bad5):.0f}, one in ten by age {RETIRE_AGE + np.percentile(bad5, 10):.0f}, "
          f"by 78 in {100*np.mean((he5[crash] > 0) & (he5[crash] <= 13)):.0f} of 100")

    # twist: the same crash runs with the 30 years played backwards (crash lands at the end)
    sc, bc = s2[crash], b2[crash]
    _, fwd, _ = run(sc, bc, 0.04, health=True)
    _, rev, _ = run(sc[:, ::-1], bc[:, ::-1], 0.04, health=True)
    print(f"TWIST same 30 years, same average return: crash first -> out of money in {fails(fwd):.0f} of 100; "
          f"played backwards (crash last) -> {fails(rev):.0f} of 100")

    # fix: a pay cut while the pot is down
    _, o0, taken0 = run(s2, b2, 0.04, health=True)
    for g in (0.10, 0.20):
        _, o, taken = run(s2, b2, 0.04, health=True, guard=g)
        print(f"FIX {g:.0%} pay cut whenever the pot is below {money(START_POT * GUARD_LINE)}: 4% runs out in "
              f"{fails(o):.0f} of 100 (crash runs: {fails(o[crash]):.0f}); "
              f"median lifetime spending {money(np.median(taken))} vs {money(np.median(taken0))}")
    pot5 = np.full(len(s2), float(START_POT))
    for t in range(5):
        pot5 = (pot5 - 0.04 * START_POT * (1 - HEALTH_SHARE + HEALTH_SHARE * (1 + HEALTH_EXTRA) ** t)) \
            * (1 + STOCK_SHARE * s2[:, t] + (1 - STOCK_SHARE) * b2[:, t] - FEE)
    print(f"crash runs: stocks fall a median {1 - np.median(first5[crash]):.0%} over the first five years; "
          f"the 4% pot is down to {money(np.median(pot5[crash]))} at 70, so $40,000 is "
          f"{0.04 * START_POT / np.median(pot5[crash]):.1%} of it")
    lo, hi = 0.02, 0.07
    for _ in range(18):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fails(run(s2, b2, mid, health=True)[1]) <= 10 else (lo, mid)
    lo2, hi2 = 0.02, 0.07
    for _ in range(18):
        mid = (lo2 + hi2) / 2
        lo2, hi2 = (mid, hi2) if fails(run(s, b, mid)[1]) <= 10 else (lo2, mid)
    print(f"highest rate that lasts in 90 of 100: {lo2:.1%} on history, {lo:.1%} from today")

    if verbose:
        print("\n--- detail ---")
        print(f"history years {years[0]}-{years[-1]} ({len(years)}), arithmetic means: stocks {stock.mean():.3f}, bonds {bond.mean():.3f}")
        for r in (0.03, 0.035, 0.04, 0.045, 0.05):
            _, o, _ = run(s, b, r); _, o2, _ = run(s2, b2, r); _, o3, _ = run(s2, b2, r, health=True)
            print(f"rate {r:.1%}: hist {fails(o):.1f} | start {fails(o2):.1f} | health {fails(o3):.1f} | crash {fails(o3[crash]):.1f} | no-crash {fails(o3[~crash]):.1f}")
        print(f"crash fifth: first-5-year real stock return median {np.median(first5[crash])-1:.1%}, "
              f"cut-off {np.quantile(first5, CRASH_SHARE)-1:.1%}; all runs median {np.median(first5)-1:.1%}")
        for r in RATES:
            pot = res[r]["health"][0]
            o = res[r]["health"][1]
            print(f"rate {r:.0%} health lens: median pot at 95 {money(np.median(pot))}, p10 {money(np.percentile(pot,10))}, "
                  f"p90 {money(np.percentile(pot,90))}; of failures, median age {RETIRE_AGE+np.median(o[o>0]):.0f}, "
                  f"p10 age {RETIRE_AGE+np.percentile(o[o>0],10):.0f}; fail by 78: {100*np.mean((o>0)&(o<=13)):.1f}, by 85: {100*np.mean((o>0)&(o<=20)):.1f}, by 90: {100*np.mean((o>0)&(o<=25)):.1f}")
        # each ingredient on its own, 4%
        sA, bA, sB, bB, _, _ = build(stock, bond, cape_ret=cape_ret)
        _, o, _ = run(sB, bA, 0.04); print(f"4%: stocks tilted only {fails(o):.1f}")
        _, o, _ = run(sA, bB, 0.04); print(f"4%: bonds tilted only {fails(o):.1f}")
        _, o, _ = run(sA, bA, 0.04, health=True); print(f"4%: history + health only {fails(o):.1f}")
        # stress tests on the 2026 base case (start + health), 4%
        for lab, kw in (("stocks 2 pts better than CAPE says", dict(stock_extra=0.02)),
                        ("stocks 2 pts worse", dict(stock_extra=-0.02)),
                        ("stocks at their long-run average (CAPE ignored)", dict(stock_extra=None)),
                        ("inflation 2 pts hotter than bonds priced in, for 10 years", dict(bond_extra=-0.02)),
                        ("bonds at their long-run average", dict(bond_extra=None))):
            if kw.get("stock_extra", 0) is None:
                x = build(stock, bond, cape_ret=float(np.expm1(np.log1p(stock).mean())))
            elif kw.get("bond_extra", 0) is None:
                x = build(stock, bond, cape_ret=cape_ret, real_yield=float(np.expm1(np.log1p(bond).mean())))
            else:
                x = build(stock, bond, cape_ret=cape_ret, **kw)
            outs = [fails(run(x[2], x[3], r, health=True)[1]) for r in RATES]
            print(f"stress - {lab}: 3% {outs[0]:.0f} | 4% {outs[1]:.0f} | 5% {outs[2]:.0f}")
        for hx in (0.0, 0.01, 0.03):
            HEALTH_EXTRA = hx
            print(f"health costs +{hx:.0%} over inflation: 4% fails {fails(run(s2, b2, 0.04, health=True)[1]):.0f}")
        HEALTH_EXTRA = 0.02
        for share in (0.5, 0.75):
            STOCK_SHARE = share
            print(f"stock share {share:.0%}: 4% fails {fails(run(s2, b2, 0.04, health=True)[1]):.0f}, 3% {fails(run(s2, b2, 0.03, health=True)[1]):.0f}")
        STOCK_SHARE = 0.60
        for sd in (1, 2, 3):
            x = build(stock, bond, seed=sd, cape_ret=cape_ret)
            print(f"seed {sd}: 4% hist {fails(run(x[0], x[1], 0.04)[1]):.1f}, health {fails(run(x[2], x[3], 0.04, health=True)[1]):.1f}")
        # real cohorts, no reshuffling: retire at the end of year Y-1, 4% rule, plain history
        for y0 in (1929, 1966, 1968, 1969, 1973, 2000):
            i = int(np.where(years == y0)[0][0])
            pot, alive_years = float(START_POT), 0
            for t in range(min(YEARS, len(years) - i)):
                if pot < 40_000:
                    break
                pot = (pot - 40_000) * (1 + STOCK_SHARE * stock[i + t] + (1 - STOCK_SHARE) * bond[i + t] - FEE)
                alive_years += 1
            print(f"real retiree, start of {y0}, 4%: lasted {alive_years} of {min(YEARS, len(years)-i)} years on record, pot now {money(pot)}")
        # exact safe rate: highest rate that survives 90 of 100
        for lens, (xs, xb, hl) in (("history", (s, b, False)), ("2026 start + health", (s2, b2, True))):
            lo, hi = 0.02, 0.07
            for _ in range(18):
                mid = (lo + hi) / 2
                if fails(run(xs, xb, mid, health=hl)[1]) <= 10: lo = mid
                else: hi = mid
            print(f"highest rate that lasts in 90 of 100, {lens}: {lo:.2%}")
