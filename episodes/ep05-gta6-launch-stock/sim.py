"""
The Simulated Hours - Episode 05
"GTA 6 Made $3.79 Billion in a Day. Should You Buy the Stock?"

Historical stress test, run 22 Nov 2026.

MODEL QUESTION
  You buy the company behind a record-breaking launch (game, film, console)
  at the close of launch day and hold 12 months. How does that do against
  the same money in an S&P 500 fund?
  Replay every such launch I could source since 2005, 10,000 times.

THE ONE DIAL
  p_hot = how much of the hype was already in the price: the chance this
  launch is the "ran hot" kind (the share beat the market by more than
  10 points in the year BEFORE launch) rather than the "cold" kind.

Not a forecast. Not financial advice. Change the numbers and re-run.
"""
import numpy as np

SEED = 22112026
RUNS = 10_000

# ----------------------------------------------------------------------------
# PARAMETERS (everything in one block)
# ----------------------------------------------------------------------------
# Take-Two today -- SOURCED (stockanalysis.com / investing.com, 20 Nov 2026 close)
TTWO_LAUNCH_WEEK_CLOSE = 210.00      # Fri 20 Nov 2026
TTWO_LAUNCH_DAY_MOVE = -3.67         # % on Thu 19 Nov 2026 (close 208.65)
TTWO_WEEK_BEFORE_CLOSE = 227.82      # Fri 13 Nov 2026 -> -7.8% over launch week
TTWO_1Y_CHANGE = -10.8               # % (investing.com, 22 Nov 2026)
SP500_1Y_CHANGE = 12.0               # % approx (Fox Business 12.3%; 6,642 on 19 Nov 2025) -- A1 ASSUMED to the point
TTWO_RUNUP_VS_MARKET = TTWO_1Y_CHANGE - SP500_1Y_CHANGE   # about -23 points -> "cold"

SAM_STAKE = 10_000                   # Sam's launch-week buy; the same in the fund
HOT_CUTOFF = 10.0                    # run-up vs market, points. A3 ASSUMED cut-off.

# Launches: (name, kind, ticker, launch date,
#            run-up vs market in the 12 months before  [points, None = not measured],
#            share vs market in the first 3 months     [points, None = not measured],
#            share 12-month return %, S&P 500 fund 12-month return %,  source flag)
# D = measured from daily adjusted closes (Stooq-based "Huge Stock Market Dataset",
#     share and SPY, launch-day close to the close 365 days later).
# M = from memory / news reports, NOT measured from a price file. Verify before publishing.
# kind: P = game publisher (the launch IS the company), C = conglomerate (it is one division)
LAUNCHES = [
    ("Xbox 360",            "C", "MSFT",  "2005-11-22",   0.7,  -6.6,   7.2,  11.6, "D"),
    ("Pirates 2",           "C", "DIS",   "2006-07-07",  16.5,  -1.6,  15.5,  20.8, "D"),
    ("PlayStation 3",       "C", "SONY",  "2006-11-17",   4.9,  25.1,  16.0,   2.4, "D"),
    ("Spider-Man 3",        "C", "SONY",  "2007-05-04",  -5.7,  -3.0, -13.2,  -6.7, "D"),
    ("Halo 3",              "C", "MSFT",  "2007-09-25",  -4.7,  25.1, -13.0, -21.5, "D"),
    ("GTA IV",              "P", "TTWO",  "2008-04-29",  45.1,  -0.7, -65.8, -37.2, "D"),
    ("The Dark Knight",     "C", "TWX",   "2008-07-18", -10.2,  -6.6, -15.7, -24.5, "D"),
    ("Modern Warfare 2",    "P", "ATVI",  "2009-11-10", -25.1,  -9.8,   3.5,  11.4, "D"),
    ("Avatar",              "C", "NWSA",  "2009-12-18",  37.4,  -0.5,   8.1,  13.1, "D"),
    ("Red Dead Redemption", "P", "TTWO",  "2010-05-18",   0.6, -22.4,  52.7,  20.0, "D"),
    ("Black Ops",           "P", "ATVI",  "2010-11-09",  -9.0,  -8.1,  12.2,   2.7, "D"),
    ("Harry Potter 7.2",    "C", "TWX",   "2011-07-15",  -3.2,   1.3,  10.2,   5.0, "D"),
    ("Modern Warfare 3",    "P", "ATVI",  "2011-11-08",  13.1, -16.8, -19.0,  11.6, "D"),
    ("The Avengers",        "C", "DIS",   "2012-05-04",  -2.5,  13.7,  53.9,  20.7, "D"),
    ("Black Ops 2",         "P", "ATVI",  "2012-11-13", -27.2,  14.9,  63.7,  32.3, "D"),
    ("GTA V",               "P", "TTWO",  "2013-09-17",  33.3,  -2.1,  35.2,  19.7, "D"),
    ("PlayStation 4",       "C", "SONY",  "2013-11-15",  54.2, -10.5,   9.5,  15.7, "D"),
    ("Xbox One",            "C", "MSFT",  "2013-11-22",   9.0,  -0.4,  30.1,  16.8, "D"),
    ("Frozen",              "C", "DIS",   "2013-11-27",  15.9,  11.9,  32.3,  16.6, "D"),
    ("Destiny",             "P", "ATVI",  "2014-09-09",  19.4, -15.7,  22.1,  -0.4, "D"),
    ("Jurassic World",      "C", "CMCSA", "2015-06-12",   1.8,   3.1,   9.0,   1.4, "D"),
    ("SW Battlefront",      "P", "EA",    "2015-11-17",  61.9,  -5.8,  15.8,   8.3, "D"),
    ("The Force Awakens",   "C", "DIS",   "2015-12-18",  18.5, -10.6,  -0.8,  15.2, "D"),
    ("Overwatch",           "P", "ATVI",  "2016-05-24",  54.1,  -1.7,  50.9,  18.1, "D"),
    ("Battlefield 1",       "P", "EA",    "2016-10-21",   4.7,  -9.9,  37.2,  22.1, "D"),
    # ---- after the price file ends (Nov 2017): from memory / news, verify ----
    ("Nintendo Switch",     "P", "NTDOY", "2017-03-03",  None,  None,  95.0,  13.0, "M"),
    ("Infinity War",        "C", "DIS",   "2018-04-27",  None,  None,  40.0,  10.0, "M"),
    ("Red Dead 2",          "P", "TTWO",  "2018-10-26",  None,  None,   5.0,  14.0, "M"),
    ("Avengers: Endgame",   "C", "DIS",   "2019-04-26",  None,  None, -28.0,  -4.0, "M"),
    ("Xbox Series X",       "C", "MSFT",  "2020-11-10",  None,  None,  57.0,  31.0, "M"),
    ("PlayStation 5",       "C", "SONY",  "2020-11-12",  None,  None,  36.0,  32.0, "M"),
    ("Cyberpunk 2077",      "P", "CDR",   "2020-12-10",  None,  None, -47.0,  28.0, "M"),  # ~PLN 362 launch-day close (sourced) -> ~190 (memory)
    ("Avatar 2",            "C", "DIS",   "2022-12-16",  None,  None,   3.0,  23.0, "M"),
    ("Nintendo Switch 2",   "P", "NTDOY", "2025-06-05",  None,  None, -40.0,  15.0, "M"),
]

# A2 ASSUMED: each replay is a real launch, wobbled: share by 6 points, fund by 2.
SHARE_JITTER = 6.0
FUND_JITTER = 2.0


# ----------------------------------------------------------------------------
def simulate(launches, runs=RUNS, share_jitter=SHARE_JITTER, fund_jitter=FUND_JITTER,
             p_hot=None, seed=SEED):
    """Each run: pick one real launch, replay its year (share AND market together), wobble it."""
    rng = np.random.default_rng(seed)
    if p_hot is None:
        pick = rng.integers(0, len(launches), size=runs)
        pool = launches
    else:
        meas = [l for l in launches if l[4] is not None]
        hot = [i for i, l in enumerate(meas) if l[4] > HOT_CUTOFF]
        cold = [i for i, l in enumerate(meas) if l[4] <= HOT_CUTOFF]
        is_hot = rng.random(runs) < p_hot
        pick = np.where(is_hot, rng.choice(hot, size=runs), rng.choice(cold, size=runs))
        pool = meas
    share = np.array([pool[i][6] for i in pick]) + rng.normal(0, share_jitter, runs)
    fund = np.array([pool[i][7] for i in pick]) + rng.normal(0, fund_jitter, runs)
    share = np.maximum(share, -99.0)
    s_usd = SAM_STAKE * (1 + share / 100)
    f_usd = SAM_STAKE * (1 + fund / 100)
    return dict(
        beats=np.mean(share > fund) * 100,
        med_share=np.median(s_usd), med_fund=np.median(f_usd),
        lose_share=np.mean(share < 0) * 100, lose_fund=np.mean(fund < 0) * 100,
        lose25_share=np.mean(share <= -25) * 100, lose25_fund=np.mean(fund <= -25) * 100,
        p10_share=np.percentile(s_usd, 10), p90_share=np.percentile(s_usd, 90),
        p10_fund=np.percentile(f_usd, 10), p90_fund=np.percentile(f_usd, 90),
        behind_2500=np.mean(s_usd - f_usd <= -2500) * 100,
        ahead_2500=np.mean(s_usd - f_usd >= 2500) * 100,
    )


def hangover(launches, runs=RUNS, seed=SEED):
    """First three months after launch, share vs market (measured launches only)."""
    rng = np.random.default_rng(seed + 7)
    x = np.array([l[5] for l in launches if l[5] is not None])
    draw = x[rng.integers(0, len(x), runs)] + rng.normal(0, 3.0, runs)
    return np.mean(draw < 0) * 100, np.median(draw), int((x < 0).sum()), len(x)


def count(launches):
    w = sum(1 for l in launches if l[6] > l[7])
    return w, len(launches)


def stress(n_sets=400):
    """Nudge every assumed input by up to half; drop up to five launches at random."""
    rng = np.random.default_rng(SEED + 1)
    out = []
    for k in range(n_sets):
        ls = list(LAUNCHES)
        for _ in range(rng.integers(0, 6)):
            ls.pop(rng.integers(0, len(ls)))
        r = simulate(ls, runs=4000, share_jitter=SHARE_JITTER * rng.uniform(0.5, 1.5),
                     fund_jitter=FUND_JITTER * rng.uniform(0.5, 1.5), seed=SEED + 10 + k)
        out.append((r["beats"], r["lose25_share"]))
    b = [o[0] for o in out]; t = [o[1] for o in out]
    return min(b), max(b), min(t), max(t)


if __name__ == "__main__":
    base = simulate(LAUNCHES)
    w, n = count(LAUNCHES)
    print("=== HERO NUMBERS (baseline, 10,000 runs) ===")
    print(f"Take-Two: launch day {TTWO_LAUNCH_DAY_MOVE}% | launch week {100*(TTWO_LAUNCH_WEEK_CLOSE/TTWO_WEEK_BEFORE_CLOSE-1):.1f}%"
          f" | 1 year {TTWO_1Y_CHANGE}% vs market about +{SP500_1Y_CHANGE:.0f}% -> run-up {TTWO_RUNUP_VS_MARKET:.0f} points (cold)")
    print(f"Launches: {n} | real record: share beat the fund in {w} of {n}")
    print(f"1. Share beats the fund after 12 months:   {base['beats']:.0f} in 100")
    print(f"2. Sam's $10,000, typical run:             share ${base['med_share']:,.0f} | fund ${base['med_fund']:,.0f}")
    print(f"3. Down a quarter or more after a year:    share {base['lose25_share']:.0f} in 100 | fund {base['lose25_fund']:.0f} in 100")
    print(f"   Loses money at all:                     share {base['lose_share']:.0f} in 100 | fund {base['lose_fund']:.0f} in 100")
    print(f"   Middle 80% of runs:                     share ${base['p10_share']:,.0f} to ${base['p90_share']:,.0f}"
          f" | fund ${base['p10_fund']:,.0f} to ${base['p90_fund']:,.0f}")
    print(f"   $2,500 or more behind the fund: {base['behind_2500']:.0f} in 100 | $2,500 or more ahead: {base['ahead_2500']:.0f} in 100")
    hb, hm, hk, hn = hangover(LAUNCHES)
    pubs = [l for l in LAUNCHES if l[1] == "P" and l[5] is not None]
    print(f"4. First 3 months, share trails the market: {hb:.0f} in 100 (real record {hk} of {hn};"
          f" game publishers {sum(1 for l in pubs if l[5] < 0)} of {len(pubs)}, typical {np.median([l[5] for l in pubs]):.0f} points)")

    print("\n=== THE DIAL: how much hype was already in the price -> share beats the fund ===")
    meas = [l for l in LAUNCHES if l[4] is not None]
    hot = [l for l in meas if l[4] > HOT_CUTOFF]; cold = [l for l in meas if l[4] <= HOT_CUTOFF]
    print(f"  real record: ran hot {count(hot)[0]} of {len(hot)} (average edge {np.mean([l[6]-l[7] for l in hot]):+.0f} points)"
          f" | cold {count(cold)[0]} of {len(cold)} (average edge {np.mean([l[6]-l[7] for l in cold]):+.0f} points)")
    for p in (0.0, 0.25, 0.5, 0.75, 1.0):
        r = simulate(LAUNCHES, p_hot=p)
        print(f"  dial {p:.0%} hot: beats the fund {r['beats']:.0f} in 100 | typical share ${r['med_share']:,.0f} vs fund ${r['med_fund']:,.0f}"
              f" | down a quarter+ {r['lose25_share']:.0f} in 100")

    print("\n=== BREAK IT ON PURPOSE ===")
    for label, ls in (("Only launches measured from the price file (25)", [l for l in LAUNCHES if l[8] == "D"]),
                      ("Only game publishers", [l for l in LAUNCHES if l[1] == "P"]),
                      ("Only conglomerates", [l for l in LAUNCHES if l[1] == "C"]),
                      ("Delete Cyberpunk and GTA IV (the two disasters)", [l for l in LAUNCHES if l[0] not in ("Cyberpunk 2077", "GTA IV")]),
                      ("Only launches since 2017 (all from memory)", [l for l in LAUNCHES if l[3] >= "2017"]),
                      ("Take-Two's own four launches", [l for l in LAUNCHES if l[2] == "TTWO"])):
        r = simulate(ls); w, n = count(ls)
        print(f"{label}: real {w} of {n} -> beats the fund {r['beats']:.0f} in 100 | down a quarter+ {r['lose25_share']:.0f} in 100")
    lo, hi, tlo, thi = stress()
    print(f"Every assumption nudged by up to half, launches dropped at random: beats the fund ranges {lo:.0f} to {hi:.0f} in 100;"
          f" down a quarter+ ranges {tlo:.0f} to {thi:.0f} in 100")

    print("\n=== CHECK AGAINST THE REAL RECORD ===")
    for name in ("GTA V", "Cyberpunk 2077"):
        l = [x for x in LAUNCHES if x[0] == name][0]
        past = [x for x in LAUNCHES if x[3] < l[3]]
        w, n = count(past)
        print(f"{name} ({l[3]}): history then said {w} of {n} beat the fund -> actual: share {l[6]:+.0f}%, fund {l[7]:+.0f}%")
    c = np.corrcoef([l[4] for l in meas], [l[6] - l[7] for l in meas])[0, 1]
    print(f"Run-up before launch vs edge after (25 measured launches): correlation {c:+.2f} (weak)")
