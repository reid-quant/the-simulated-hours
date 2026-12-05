"""
The Simulated Hours - Episode 08: Never Pay Off Your Mortgage Early? We Ran the Math.

Two neighbours, the same 30-year fixed mortgage, the same spare $500 a month:
  PAYER    : sends the $500 to the mortgage every month. The month the loan is
             gone, the whole old payment plus the $500 goes into an index fund.
  INVESTOR : pays the mortgage on schedule for 30 years and puts the $500 into
             the same index fund from month one.
Both spend exactly the same number of dollars every month for 360 months and both
own the house outright at the end. The only thing compared is the fund each one
is holding at month 360, after tax, in today's dollars.

History engine: block bootstrap of real US months, Jan 1926 - Dec 2022, in 5-year
blocks, keeping each month's stock return and inflation together.

Data: data/shiller_sp500_monthly.csv, a copy of github.com/datasets/s-and-p-500
(Shiller monthly price, dividend and CPI).

Usage:  python sim.py                       (hero numbers)
        python sim.py v                     (also prints every stress test from the video)
        python sim.py fan <out.csv> [rate]  (month-by-month paths for the fan chart)
"""
import csv
import os
import sys
import numpy as np

# ---------------- inputs (as of 22 Nov 2026) ----------------
LOAN        = 400_000    # round number; MBA's average purchase loan was about $470,000 in May 2026
TERM_MONTHS = 360        # 30-year fixed
EXTRA       = 500        # spare dollars a month, the same for both neighbours, never raised
RATES       = (0.03, 0.05, 0.07)
TODAY_RATE  = 0.0728     # Freddie Mac 30-year average, 19 Nov 2026
DIV_TAX     = 0.15       # tax on dividends every year (taxable account)
CAP_GAINS   = 0.15       # tax on the gain when the fund is counted at the end
FUND_FEE    = 0.0005     # index fund fee, a year
DEDUCT      = 0.0        # share of mortgage interest that comes back at tax time (0 = standard deduction)
HIST_START  = 1926
HIST_END    = 2022
BLOCK       = 60         # months
N_RUNS      = 20_000
SEED        = 20261122


def load_history(path, start=HIST_START, end=HIST_END):
    """Monthly (price return, dividend return, inflation) for start..end."""
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows.append((int(r["Date"][:4]), float(r["SP500"]), float(r["Dividend"]),
                         float(r["Consumer Price Index"])))
    out = []
    for i in range(1, len(rows)):
        y, p1, d1, c1 = rows[i]
        _, p0, _, c0 = rows[i - 1]
        if start <= y <= end:
            out.append((p1 / p0 - 1, d1 / 12 / p0, c1 / c0 - 1))
    return np.array(out)


def draw_paths(hist, months, n, rng):
    T = len(hist)
    n_blocks = -(-months // BLOCK)
    starts = rng.integers(0, T, size=(n, n_blocks))
    idx = (starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % T
    return hist[idx.reshape(n, -1)[:, :months]]


def payment(rate, loan=LOAN, months=TERM_MONTHS):
    m = rate / 12
    return loan * m / (1 - (1 + m) ** -months)


def payoff_schedule(rate, extra=EXTRA, loan=LOAN, months=TERM_MONTHS, deduct=DEDUCT):
    """Month by month: what the payer sends the fund, what the investor sends the fund."""
    m = rate / 12
    pmt = payment(rate, loan, months)
    bal_p, bal_i = loan, loan
    pay_fund, inv_fund = np.zeros(months), np.zeros(months)
    done, int_p, int_i = None, 0.0, 0.0
    for t in range(months):
        ip, ii = bal_p * m, bal_i * m
        int_p += ip
        int_i += ii
        bal_i = bal_i + ii - pmt
        budget = pmt + extra
        if bal_p > 0:
            due = bal_p + ip
            paid = min(budget, due)
            bal_p = due - paid
            pay_fund[t] = budget - paid
            if bal_p <= 1e-6 and done is None:
                done, bal_p = t + 1, 0.0
        else:
            pay_fund[t] = budget
        inv_fund[t] = extra
        # interest that comes back at tax time goes into the fund (stress test only)
        pay_fund[t] += deduct * ip
        inv_fund[t] += deduct * ii
    return dict(pmt=pmt, done=done, pay_fund=pay_fund, inv_fund=inv_fund,
                int_payer=int_p, int_investor=int_i)


def grow(contrib, price_r, div_r, div_tax=DIV_TAX, cap_gains=CAP_GAINS, panic=None, infl=None,
         track=False):
    """Fund value after tax at the end. contrib is a length-M vector, returns are (n, M).
    With track=True also returns the after-tax value month by month."""
    n, M = price_r.shape
    port, basis = np.zeros(n), np.zeros(n)
    fee = FUND_FEE / 12
    if panic:
        drop, wait = panic
        idx, peak = np.ones(n), np.ones(n)
        out_left = np.zeros(n, dtype=int)
    path = np.zeros((n, M)) if track else None
    for t in range(M):
        port += contrib[t]
        basis += contrib[t]
        net_div = div_r[:, t] * (1 - div_tax)
        if panic:
            idx *= 1 + price_r[:, t] + div_r[:, t]
            peak = np.maximum(peak, idx)
            trigger = (out_left == 0) & (idx <= peak * (1 - drop))
            out_left[trigger] = wait
            peak[trigger] = idx[trigger]          # the next scare is measured from here
            inside = out_left == 0
            g = np.where(inside, price_r[:, t] - fee + net_div, infl[:, t])   # cash keeps up with prices
            basis += np.where(inside, port * net_div, 0.0)
            out_left = np.maximum(out_left - 1, 0)
        else:
            g = price_r[:, t] - fee + net_div
            basis += port * net_div
        port *= 1 + g
        if track:
            path[:, t] = port - cap_gains * np.clip(port - basis, 0, None)
    after = port - cap_gains * np.clip(port - basis, 0, None)
    return (after, path) if track else after


def simulate(hist, rate, n=N_RUNS, seed=SEED, stock_cut=0.0, extra=EXTRA, term=TERM_MONTHS,
             div_tax=DIV_TAX, cap_gains=CAP_GAINS, deduct=DEDUCT, invest_share=1.0,
             payer_reinvests=1.0, panic=None, want_track=False):
    """Returns the two fund values at the end, in today's dollars."""
    rng = np.random.default_rng(seed)
    paths = draw_paths(hist, term, n, rng)
    price_r = paths[:, :, 0] - stock_cut / 12
    div_r, infl = paths[:, :, 1], paths[:, :, 2]
    cpi = np.cumprod(1 + infl, axis=1)
    s = payoff_schedule(rate, extra=extra, months=term, deduct=deduct)
    inv_c = s["inv_fund"] * invest_share            # the investor only invests a share of the $500
    pay_c = s["pay_fund"] * payer_reinvests         # the payer only invests a share of the freed payment
    if panic:
        inv = grow(inv_c, price_r, div_r, div_tax, cap_gains, panic=panic, infl=infl)
        pay = grow(pay_c, price_r, div_r, div_tax, cap_gains)
        tracks = None
    elif want_track:
        inv, inv_t = grow(inv_c, price_r, div_r, div_tax, cap_gains, track=True)
        pay, pay_t = grow(pay_c, price_r, div_r, div_tax, cap_gains, track=True)
        tracks = (inv_t, pay_t)
    else:
        inv = grow(inv_c, price_r, div_r, div_tax, cap_gains)
        pay = grow(pay_c, price_r, div_r, div_tax, cap_gains)
        tracks = None
    out = dict(investor=inv / cpi[:, -1], payer=pay / cpi[:, -1], sched=s, cpi=cpi)
    if tracks:
        out["inv_track"], out["pay_track"] = tracks
    return out


def balances(rate, extra=EXTRA, loan=LOAN, months=TERM_MONTHS):
    """What each neighbour still owes at the end of every month (investor, payer)."""
    m, pmt = rate / 12, payment(rate, loan, months)
    bi, bp, out_i, out_p = loan, loan, [], []
    for _ in range(months):
        bi = bi * (1 + m) - pmt
        bp = max(bp * (1 + m) - (pmt + extra), 0.0)
        out_i.append(max(bi, 0.0))
        out_p.append(bp)
    return np.array(out_i), np.array(out_p)


def export_fan(hist, rate, path, n_sample=300):
    """Month-by-month lead of the investor over the payer for the Monte Carlo fan chart:
    (her fund - what she owes) - (his fund - what he owes), after tax, in today's dollars."""
    r = simulate(hist, rate, want_track=True)
    bi, bp = balances(rate)
    gap = ((r["inv_track"] - bi) - (r["pay_track"] - bp)) / r["cpi"]
    pct = np.percentile(gap, [5, 10, 25, 50, 75, 90, 95], axis=0)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "p5", "p10", "p25", "p50", "p75", "p90", "p95"] + [f"run{i}" for i in range(n_sample)])
        for t in range(gap.shape[1]):
            w.writerow([t + 1] + [round(x) for x in pct[:, t]] + [round(x) for x in gap[:n_sample, t]])
    return gap


def summary(r):
    gap = r["investor"] - r["payer"]
    return dict(win=100 * np.mean(gap > 0), med=np.median(gap),
                p10=np.percentile(gap, 10), p90=np.percentile(gap, 90),
                inv=np.median(r["investor"]), pay=np.median(r["payer"]))


def breakeven(hist, lo=0.02, hi=0.14, **kw):
    """Mortgage rate where investing wins exactly half the futures."""
    for _ in range(22):
        mid = (lo + hi) / 2
        if summary(simulate(hist, mid, **kw))["win"] > 50:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def rate_for_odds(hist, target, lo=0.01, hi=0.16, **kw):
    """Mortgage rate where investing wins `target` futures out of 100."""
    for _ in range(22):
        mid = (lo + hi) / 2
        if summary(simulate(hist, mid, **kw))["win"] > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def money(x):
    return f"${x:,.0f}" if x >= 0 else f"-${-x:,.0f}"


if __name__ == "__main__":
    DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "shiller_sp500_monthly.csv")
    hist = load_history(DATA)
    if len(sys.argv) > 2 and sys.argv[1] == "fan":
        rate = float(sys.argv[3]) if len(sys.argv) > 3 else 0.03
        g = export_fan(hist, rate, sys.argv[2])
        print(f"fan paths at {rate:.0%} written to {sys.argv[2]}; lead at month 360: median {money(np.median(g[:, -1]))}; "
              f"investor ahead at year 10 in {100*np.mean(g[:, 119] > 0):.0f} of 100, at year 20 in {100*np.mean(g[:, 239] > 0):.0f}")
        sys.exit()
    verbose = len(sys.argv) > 1 and sys.argv[1] == "v"

    print("HERO NUMBERS (20,000 runs, a $400,000 30-year mortgage, a spare $500 a month, today's dollars)")
    res = {}
    for i, rate in enumerate(RATES, 1):
        r = simulate(hist, rate)
        s, sch = summary(r), r["sched"]
        res[rate] = (r, s)
        print(f"{i}. Mortgage at {rate:.0%}: investing the $500 beats paying down in {s['win']:.0f} of 100 futures; "
              f"middle run {money(s['med'])} {'ahead' if s['med'] > 0 else 'behind'} "
              f"(rough run {money(s['p10'])}, great run {money(s['p90'])})")
    be = breakeven(hist)
    print(f"4. Breakeven: the coin flips at a mortgage rate of {be:.2%}. Above it, paying the house off wins more often than not.")
    r_today = simulate(hist, TODAY_RATE)
    st = summary(r_today)
    print(f"5. At today's 30-year rate of {TODAY_RATE:.2%}: investing wins {st['win']:.0f} of 100; middle run {money(st['med'])}")
    sch7 = res[0.07][0]["sched"]
    print(f"6. The payer at 7%: mortgage gone after {sch7['done']/12:.1f} years "
          f"({(TERM_MONTHS - sch7['done'])/12:.1f} years early), {money(sch7['int_investor'] - sch7['int_payer'])} less interest paid")

    if verbose:
        print("\n--- detail ---")
        print(f"history: {len(hist)} months {HIST_START}-{HIST_END}; mean yearly stock return "
              f"{((1 + hist[:,0] + hist[:,1]).prod() ** (12/len(hist)) - 1):.3%} (compound), "
              f"inflation {((1 + hist[:,2]).prod() ** (12/len(hist)) - 1):.3%}")
        for rate in (0.03, 0.04, 0.05, 0.06, 0.07, TODAY_RATE, 0.08, 0.09, 0.10):
            r = res[rate][0] if rate in res else simulate(hist, rate)
            s, sch = summary(r), r["sched"]
            print(f"rate {rate:.2%}: pmt {money(sch['pmt'])}/mo; payer done in {sch['done']} months ({sch['done']/12:.1f} yrs, "
                  f"{(360 - sch['done'])/12:.1f} early); interest saved {money(sch['int_investor'] - sch['int_payer'])}; "
                  f"total interest on schedule {money(sch['int_investor'])}; "
                  f"investor wins {s['win']:.1f}; gap p10/p50/p90 {money(s['p10'])} / {money(s['med'])} / {money(s['p90'])}; "
                  f"median fund investor {money(s['inv'])}, payer {money(s['pay'])}")
        print(f"rate where investing wins 90 of 100: {rate_for_odds(hist, 90):.2%}; 75 of 100: {rate_for_odds(hist, 75):.2%}; "
              f"25 of 100: {rate_for_odds(hist, 25):.2%}; 10 of 100: {rate_for_odds(hist, 10):.2%}")
        # how far the result moves with the seed
        for sd in (1, 2, 3):
            print(f"seed {sd}: breakeven {breakeven(hist, seed=sd):.2%}; 3% win {summary(simulate(hist, .03, seed=sd))['win']:.1f}, "
                  f"med {money(summary(simulate(hist, .03, seed=sd))['med'])}; 7% win {summary(simulate(hist, .07, seed=sd))['win']:.1f}, "
                  f"med {money(summary(simulate(hist, .07, seed=sd))['med'])}")
        # liquidity: what the investor can reach at year 10, and what the payer still owes
        for rate in (0.03, 0.07):
            r = simulate(hist, rate, want_track=True)
            t = 119
            fund = r["inv_track"][:, t]                    # after tax, year-10 dollars
            bi, bp = balances(rate)
            print(f"year 10 at {rate:.0%}: investor's fund after tax p10/p50/p90 (year-10 $) {[money(x) for x in np.percentile(fund, [10, 50, 90])]}; "
                  f"in today's $ median {money(np.median(fund / r['cpi'][:, t]))}; put in {money(EXTRA * 120)}; "
                  f"investor owes {money(bi[t])}, payer owes {money(bp[t])} (payer owes {money(bi[t] - bp[t])} less); "
                  f"payer's required payment is still {money(payment(rate))}, payer's fund {money(np.median(r['pay_track'][:, t]))}; "
                  f"fund worth less than the extra debt in {100*np.mean(fund < bi[t] - bp[t]):.0f} of 100; "
                  f"fund worth less than she put in, in {100*np.mean(fund < EXTRA*120):.0f} of 100")
        # stress tests
        def line(label, **kw):
            parts = []
            for rate in RATES:
                s = summary(simulate(hist, rate, **kw))
                parts.append(f"{rate:.0%}: wins {s['win']:.0f}, med {money(s['med'])}")
            print(f"{label}: " + " | ".join(parts) + f" | breakeven {breakeven(hist, **kw):.2%}")
        line("base")
        line("stocks 1 pt/yr weaker", stock_cut=0.01)
        line("stocks 2 pts/yr weaker", stock_cut=0.02)
        line("stocks 3 pts/yr weaker", stock_cut=0.03)
        line("tax-free account (401k/Roth)", div_tax=0.0, cap_gains=0.0)
        line("interest deductible at 22%", deduct=0.22)
        line("investor invests half the $500", invest_share=0.5)
        line("investor invests 80% of the $500", invest_share=0.8)
        line("payer invests half the freed payment", payer_reinvests=0.5)
        line("payer spends the freed payment", payer_reinvests=0.0)
        line("investor panics: sells at -30%, out 24 months", panic=(0.30, 24))
        line("investor panics: sells at -20%, out 36 months", panic=(0.20, 36))
        line("extra $250", extra=250)
        line("extra $1,000", extra=1000)
        h76 = load_history(DATA, 1976, 2022)
        parts = []
        for rate in RATES:
            s = summary(simulate(h76, rate))
            parts.append(f"{rate:.0%}: wins {s['win']:.0f}, med {money(s['med'])}")
        print("history 1976-2022 only: " + " | ".join(parts) + f" | breakeven {breakeven(h76):.2%}")
        h66 = load_history(DATA, 1966, 1981)
        print(f"history 1966-1981 only (stagflation): 3% wins {summary(simulate(h66, .03))['win']:.0f}; 7% wins {summary(simulate(h66, .07))['win']:.0f}")
        # share of the investor's worst outcomes
        for rate in RATES:
            r = res[rate][0]
            gap = r["investor"] - r["payer"]
            print(f"{rate:.0%}: investor behind by $50K+ in {100*np.mean(gap < -50_000):.0f} of 100; ahead by $100K+ in {100*np.mean(gap > 100_000):.0f}; "
                  f"ahead by $250K+ in {100*np.mean(gap > 250_000):.0f}")
        # the payer when the loan has 20 years left instead of 30
        for rate in (0.03, 0.07):
            s = summary(simulate(hist, rate, term=240))
            print(f"(loan and horizon cut to 20 years, same $400K) {rate:.0%}: wins {s['win']:.0f}, med {money(s['med'])}")
