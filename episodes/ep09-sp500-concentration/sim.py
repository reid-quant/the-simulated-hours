"""
The Simulated Hours - Episode 09: Your S&P 500 Index Fund Isn't Diversified Anymore.

Question: when the index is this top-heavy, what did the ten years after the last
three big concentration peaks do to a cap-weighted index fund, and to the same
stocks held in equal slices?

  CAP   : the largest US companies, weighted by size (how an S&P 500 fund works).
  EQUAL : the same companies, every one the same slice, rebalanced monthly.

Proxy (the S&P 500 only starts in 1957 and its equal-weight index in 1990):
Ken French's "Portfolios Formed on Size", the 'Hi 30' group = US stocks above the
NYSE 70th size percentile (194 companies in 1929, 418 in 1973, 655 in 2000),
value-weighted vs equal-weighted, monthly, CRSP data. Inflation: Shiller CPI.

History engine: each of the 20,000 runs builds a 10-year future out of 12-month
blocks taken from the ten years after the three peaks (market tops of Sep 1929,
Jan 1973, Mar 2000). A block may start on any month and wraps round inside its era. Each month keeps its cap return, equal return and inflation
together. Everything is in today's dollars.

Data:   data/largecap_cap_vs_equal_monthly.csv (columns: month, size-weighted return %,
        equal-weighted return %, inflation %, number of companies, source vintage;
        the README says where each column comes from)

Usage:  python sim.py          hero numbers
        python sim.py v        also print history and every stress test
        python sim.py v x      also write chart-data.csv (month-by-month percentiles)
"""
import csv
import sys
import numpy as np

START      = 100_000            # Sam's balance today
MONTHLY    = 500                # her contribution in the 'keeps paying in' test
YEARS      = 10
BLOCK      = 12                 # months per block
N_RUNS     = 20_000
SEED       = 20261122
PEAKS      = {"1929": "192909", "1973": "197301", "2000": "200004"}   # month each post-peak decade starts
FEE_CAP    = 0.0003             # 0.03% a year, a typical S&P 500 index fund
FEE_EQUAL  = 0.0020             # 0.20% a year, the largest equal-weight S&P 500 fund
TOP10_NOW  = 0.39               # S&P Dow Jones Indices, 30 Sep 2026: 39.1%
TOP10_2000 = 0.27               # dot-com peak (Goldman Sachs figure)


def load(path):
    months, cap, eq, inf = [], [], [], []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            months.append(r["month"])
            cap.append(float(r["cap_weight_ret_pct"]) / 100)
            eq.append(float(r["equal_weight_ret_pct"]) / 100)
            inf.append(float(r["inflation_pct"]) / 100)
    return months, np.array(cap), np.array(eq), np.array(inf)


def window(months, start, n):
    i = months.index(start)
    return i, i + n


def real(ret, inf):
    return (1 + ret) / (1 + inf) - 1


def draw(wins, n_months, n, rng, block=BLOCK):
    """Index of every month of every run. A block starts on any month of a window and
    wraps round inside that window, so every month is equally likely to be drawn."""
    nb = -(-n_months // block)
    starts = np.concatenate([np.arange(a, b) for a, b in wins])
    lo = np.concatenate([np.full(b - a, a) for a, b in wins])
    ln = np.concatenate([np.full(b - a, b - a) for a, b in wins])
    pick = rng.integers(0, len(starts), size=(n, nb))
    s0, a0, l0 = starts[pick], lo[pick], ln[pick]
    idx = a0[:, :, None] + (s0[:, :, None] - a0[:, :, None] + np.arange(block)[None, None, :]) % l0[:, :, None]
    return idx.reshape(n, -1)[:, :n_months]


def run_paths(rc, re_, idx, monthly=0.0, amplify=1.0):
    """Wealth paths in today's dollars. amplify stretches the cap-vs-equal gap each month."""
    c, e = rc[idx], re_[idx]
    if amplify != 1.0:
        c = e + (c - e) * amplify
    c = (1 + c) * (1 - FEE_CAP) ** (1 / 12)
    e = (1 + e) * (1 - FEE_EQUAL) ** (1 / 12)
    n, T = idx.shape
    wc, we = np.empty((n, T + 1)), np.empty((n, T + 1))
    wc[:, 0] = we[:, 0] = START
    for t in range(T):
        wc[:, t + 1] = wc[:, t] * c[:, t] + monthly
        we[:, t + 1] = we[:, t] * e[:, t] + monthly
    return wc, we


def max_drop(w):
    peak = np.maximum.accumulate(w, axis=1)
    return (w / peak - 1).min(axis=1)


def simulate(data, pool="peaks", years=YEARS, n=N_RUNS, seed=SEED, monthly=0.0, amplify=1.0, block=None):
    months, cap, eq, inf = data
    rc, re_ = real(cap, inf), real(eq, inf)
    T = years * 12
    if pool == "peaks":
        wins = [window(months, s, T) for s in PEAKS.values()]
    elif pool == "all":
        wins = [(0, len(months))]
    elif pool == "last10":
        wins = [(len(months) - 120, len(months))]
    else:
        wins = [window(months, PEAKS[pool], T)]
    rng = np.random.default_rng(seed)
    idx = draw(wins, T, n, rng, block or BLOCK)
    return run_paths(rc, re_, idx, monthly, amplify)


def history(data):
    """What actually happened to $100K in the ten and twenty years after each peak (no reshuffling)."""
    months, cap, eq, inf = data
    rc, re_ = real(cap, inf), real(eq, inf)
    out = {}
    for name, s in PEAKS.items():
        i = months.index(s)
        row = {}
        for label, r, fee in (("cap", rc, FEE_CAP), ("equal", re_, FEE_EQUAL)):
            w = START * np.cumprod((1 + r[i:]) * (1 - fee) ** (1 / 12))
            w = np.concatenate([[START], w])
            under = np.where(w < START)[0]                 # months the balance is below where it started
            last_under = under[under <= 480].max() if len(under) else 0
            row[label] = dict(y10=w[120], y20=w[240], low=w[:121].min(), drop=(w[:121] / np.maximum.accumulate(w[:121]) - 1).min(),
                              back_years=(last_under + 1) / 12)
        out[name] = row
    return out


def export(wc, we, path="chart-data.csv"):
    """Month-by-month percentiles for the Mode B charts, so they are drawn from the exact results."""
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "cap_p10", "cap_p50", "cap_p90", "equal_p10", "equal_p50", "equal_p90"])
        pc, pe = np.percentile(wc, [10, 50, 90], axis=0), np.percentile(we, [10, 50, 90], axis=0)
        for t in range(wc.shape[1]):
            w.writerow([t] + [round(float(x)) for x in pc[:, t]] + [round(float(x)) for x in pe[:, t]])


def money(x):
    return f"${x:,.0f}"


def summary(wc, we, label=""):
    ec, ee = wc[:, -1], we[:, -1]
    gap = ee - ec
    return dict(cap=np.median(ec), equal=np.median(ee), gap=np.median(gap), eq_ahead=100 * np.mean(gap > 0),
                cap_lost=100 * np.mean(ec < START), eq_lost=100 * np.mean(ee < START),
                cap_p10=np.percentile(ec, 10), cap_p90=np.percentile(ec, 90),
                eq_p10=np.percentile(ee, 10), eq_p90=np.percentile(ee, 90),
                gap_p10=np.percentile(gap, 10), gap_p90=np.percentile(gap, 90),
                cap_drop=np.median(max_drop(wc)), eq_drop=np.median(max_drop(we)),
                cap_half=100 * np.mean(max_drop(wc) <= -0.5), eq_half=100 * np.mean(max_drop(we) <= -0.5))


if __name__ == "__main__":
    import os
    data = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "largecap_cap_vs_equal_monthly.csv"))
    verbose = "v" in sys.argv[1:]
    wc, we = simulate(data)
    if "x" in sys.argv[1:]:
        export(wc, we)
    s = summary(wc, we)
    h = history(data)

    print("HERO NUMBERS (20,000 runs, $100,000, ten years after a concentration peak, today's dollars)")
    print(f"1. The index fund ends the decade worth LESS than it started in {s['cap_lost']:.0f} of 100 futures "
          f"(median {money(s['cap'])}).")
    print(f"2. Same stocks in equal slices: median {money(s['equal'])}, ahead of the index fund in "
          f"{s['eq_ahead']:.0f} of 100, by a median {money(s['gap'])}.")
    print(f"3. Equal slices still lose money in {s['eq_lost']:.0f} of 100, and the worst drop on the way is no smaller: "
          f"median {s['cap_drop']:.0%} for the index fund, {s['eq_drop']:.0%} for equal slices.")
    k = simulate(data, monthly=MONTHLY)
    paid = START + MONTHLY * 120
    print(f"4. Twist - Sam keeps paying in ${MONTHLY} a month (pays in {money(paid)} in all): index fund median "
          f"{money(np.median(k[0][:, -1]))}, below what she paid in in {100*np.mean(k[0][:, -1] < paid):.0f} of 100; "
          f"equal slices {money(np.median(k[1][:, -1]))}.")
    a = summary(*simulate(data, pool="all"))
    l = summary(*simulate(data, pool="last10"))
    print(f"5. Stress - any decade from 1926 on, not just after peaks: index fund loses in {a['cap_lost']:.0f} of 100, "
          f"median {money(a['cap'])}; equal slices ahead in {a['eq_ahead']:.0f} of 100 by {money(a['gap'])}.")
    print(f"   Stress - the next decade looks like the last one: index fund median {money(l['cap'])}, "
          f"equal slices BEHIND by {money(-l['gap'])}, ahead in only {l['eq_ahead']:.0f} of 100.")

    if verbose:
        print("\n--- what actually happened to $100,000 after each peak (today's dollars, after fund fees) ---")
        for name, row in h.items():
            c, e = row["cap"], row["equal"]
            print(f"{name}: after 10y cap {money(c['y10'])} equal {money(e['y10'])} | after 20y cap {money(c['y20'])} "
                  f"equal {money(e['y20'])} | worst drop cap {c['drop']:.0%} equal {e['drop']:.0%} | "
                  f"last month under water: cap {c['back_years']:.1f}y equal {e['back_years']:.1f}y")
        print("\n--- base case detail ---")
        for key, v in s.items():
            print(f"{key:9s} {v:,.1f}" if abs(v) > 1 else f"{key:9s} {v:.3f}")
        ann = lambda x: (x / START) ** (1 / YEARS) - 1
        print(f"median real return a year: cap {ann(s['cap']):.2%}, equal {ann(s['equal']):.2%}")
        print(f"equal ahead by $25K+: {100*np.mean(we[:,-1]-wc[:,-1] >= 25_000):.0f} of 100; "
              f"cap ahead by $10K+: {100*np.mean(wc[:,-1]-we[:,-1] >= 10_000):.0f} of 100")
        print(f"cap fund doubles: {100*np.mean(wc[:,-1] >= 2*START):.0f} of 100; equal doubles: {100*np.mean(we[:,-1] >= 2*START):.0f}")
        print(f"cap below $75K: {100*np.mean(wc[:,-1] < 75_000):.0f}; equal below $75K: {100*np.mean(we[:,-1] < 75_000):.0f}")
        for p in PEAKS:
            x = summary(*simulate(data, pool=p))
            print(f"pool = only the decade after {p}: cap {money(x['cap'])} lost in {x['cap_lost']:.0f}; equal {money(x['equal'])} "
                  f"lost in {x['eq_lost']:.0f}; equal ahead {x['eq_ahead']:.0f} by {money(x['gap'])}")
        x = summary(*simulate(data, years=20))
        print(f"20-year horizon after peaks: cap {money(x['cap'])} lost in {x['cap_lost']:.0f}; equal {money(x['equal'])}; "
              f"equal ahead {x['eq_ahead']:.0f} by {money(x['gap'])}")
        print(f"all-history pool: cap p10/p50/p90 {money(a['cap_p10'])}/{money(a['cap'])}/{money(a['cap_p90'])}; equal {money(a['equal'])}; "
              f"eq lost {a['eq_lost']:.0f}; drops cap {a['cap_drop']:.0%} equal {a['eq_drop']:.0%}")
        print(f"last-10-years pool: cap lost {l['cap_lost']:.0f}, equal {money(l['equal'])}, equal lost {l['eq_lost']:.0f}")
        amp = TOP10_NOW / TOP10_2000
        x = summary(*simulate(data, amplify=amp))
        print(f"gap stretched x{amp:.2f} (today's top-10 share vs 2000's): cap {money(x['cap'])} lost in {x['cap_lost']:.0f}; "
              f"equal ahead {x['eq_ahead']:.0f} by {money(x['gap'])}; cap drop {x['cap_drop']:.0%}")
        kc, ke = k
        print(f"keeps paying in: cap p10/p50/p90 {[money(v) for v in np.percentile(kc[:,-1],[10,50,90])]}; equal median {money(np.median(ke[:,-1]))}; "
              f"equal ahead {100*np.mean(ke[:,-1]>kc[:,-1]):.0f} by {money(np.median(ke[:,-1]-kc[:,-1]))}; equal below paid-in {100*np.mean(ke[:,-1]<paid):.0f}")
        k20 = simulate(data, monthly=MONTHLY, years=20)
        paid20 = START + MONTHLY * 240
        print(f"keeps paying in, 20 years (paid in {money(paid20)}): cap {money(np.median(k20[0][:,-1]))} below paid-in {100*np.mean(k20[0][:,-1]<paid20):.0f}; "
              f"equal {money(np.median(k20[1][:,-1]))}")
        for b in (6, 24, 60):
            x = summary(*simulate(data, block=b))
            print(f"block {b} months: cap {money(x['cap'])} lost {x['cap_lost']:.0f}; equal ahead {x['eq_ahead']:.0f} by {money(x['gap'])}")
        for sd in (1, 2, 3):
            x = summary(*simulate(data, seed=sd))
            print(f"seed {sd}: cap {money(x['cap'])} lost {x['cap_lost']:.0f}; equal {money(x['equal'])} ahead {x['eq_ahead']:.0f} by {money(x['gap'])}; eq lost {x['eq_lost']:.0f}")
        months, cap, eq, inf = data
        for lab, a_, b_ in (("1926-2023", 0, len(months)), ("last 10y", len(months) - 120, len(months))):
            g = lambda r: np.prod(1 + real(r[a_:b_], inf[a_:b_])) ** (12 / (b_ - a_)) - 1
            print(f"{lab}: real return a year cap {g(cap):.2%} equal {g(eq):.2%}  ({months[a_]}..{months[b_-1]})")
