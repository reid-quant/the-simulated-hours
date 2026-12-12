"""The Simulated Hours #9: Why the "Wrong" Debt Strategy Actually Works Better.

Part 1 (exact arithmetic): four debts, $850 a month, avalanche vs snowball.
Part 2 (behaviour, 20,000 borrowers): same plans, plus a quit risk that is
high in year one and falls each time an account hits zero.

Every behavioural parameter below is a GUESS chosen before the run. They are
not fitted to any data set and were not tuned to hit the script's numbers.
Plain numpy, fixed seed.
"""
import numpy as np

SEED = 9
N = 20_000
BUDGET = 850.0
DEBTS = [  # name, balance, APR
    ("Card A", 1200.0, 0.17),
    ("Card B", 3800.0, 0.21),
    ("Card C", 7500.0, 0.24),
    ("Loan D", 11500.0, 0.19),
]
# Minimum payment: 2% of the current balance, $25 floor (a common card rule).
MIN_PCT, MIN_FLOOR = 0.02, 25.0
AVALANCHE = [2, 1, 3, 0]   # highest APR first
SNOWBALL = [0, 1, 2, 3]    # smallest balance first

# Behaviour (GUESSES)
BASE_QUIT_Y1 = 0.030       # monthly chance of giving up, months 1-12
BASE_QUIT_LATER = 0.015    # months 13+
CLOSED_MULT = [1.0, 0.6, 0.35, 0.25]  # quit risk multiplier by accounts closed
GRIT_SIGMA = 0.5           # spread of personal persistence (lognormal)
SHOCK_P = 0.03             # monthly chance of a surprise bill
SHOCK_QUIT_NONE_CLOSED = 0.25  # chance a shock ends the plan, no minimum freed yet
SHOCK_QUIT_SOME_CLOSED = 0.10  # same, once a minimum payment has been freed


def minimum(bal):
    return np.minimum(bal, np.maximum(MIN_FLOOR, MIN_PCT * bal))


def schedule(order, budget=BUDGET, roll_freed=True, debts=DEBTS):
    """Exact month-by-month plan. Interest accrues, then payments go out."""
    bal = np.array([d[1] for d in debts])
    r = np.array([d[2] for d in debts]) / 12
    orig_total = budget
    closed_at = [None] * len(debts)
    interest = 0.0
    m = 0
    hist = [bal.copy()]
    mins_hist = []
    while bal.sum() > 0.005 and m < 1200:
        m += 1
        it = bal * r
        bal += it
        interest += it.sum()
        mins = np.where(bal > 0, minimum(bal), 0.0)
        mins_hist.append(mins.sum())
        if roll_freed:
            pay = orig_total
        else:  # freed minimums get spent: total = budget minus minimums of closed cards at start
            pay = orig_total - sum(minimum(np.array([debts[i][1]]))[0]
                                   for i in range(len(debts)) if closed_at[i] is not None)
        bal -= mins
        extra = pay - mins.sum()
        for i in order:
            if bal[i] > 0 and extra > 0:
                x = min(extra, bal[i]); bal[i] -= x; extra -= x
        for i in range(len(debts)):
            if bal[i] <= 0.005 and closed_at[i] is None:
                closed_at[i] = m; bal[i] = 0.0
        hist.append(bal.copy())
    return dict(months=m, interest=interest, closed_at=closed_at,
                history=np.array(hist), min_due=np.array(mins_hist))


def closed_count_by_month(plan):
    n = plan["months"]
    out = np.zeros(n + 1, dtype=int)
    for c in plan["closed_at"]:
        out[c:] += 1
    return out  # out[t] = accounts closed by end of month t


def finish_rate(plan, rng):
    cc = closed_count_by_month(plan)
    grit = rng.lognormal(-GRIT_SIGMA**2 / 2, GRIT_SIGMA, N)  # mean 1
    active = np.ones(N, bool)
    for t in range(1, plan["months"] + 1):
        closed_before = cc[t - 1]
        base = BASE_QUIT_Y1 if t <= 12 else BASE_QUIT_LATER
        h = np.clip(base * CLOSED_MULT[min(closed_before, 3)] * grit, 0, 1)
        quit = rng.random(N) < h
        shock = rng.random(N) < SHOCK_P
        sq = SHOCK_QUIT_NONE_CLOSED if closed_before == 0 else SHOCK_QUIT_SOME_CLOSED
        quit |= shock & (rng.random(N) < sq)
        active &= ~quit
    return active.mean()


def main():
    av, sn = schedule(AVALANCHE), schedule(SNOWBALL)
    print("=== Exact arithmetic: $24,000 across 4 debts, $850/month ===")
    print(f"Minimums: {MIN_PCT:.0%} of balance, ${MIN_FLOOR:.0f} floor; interest monthly (APR/12)")
    for name, p in (("Avalanche", av), ("Snowball", sn)):
        first = min(p["closed_at"])
        print(f"{name:9s}: debt-free month {p['months']}, interest ${p['interest']:,.0f}, "
              f"first account closed month {first}, close months {p['closed_at']}")
    d = sn["interest"] - av["interest"]
    print(f"Extra interest for snowball: ${d:,.0f} (${d / sn['months']:.2f} a month)")

    spend = schedule(SNOWBALL, roll_freed=False)
    print(f"Snowball if freed minimums are spent, not rolled: {spend['months']} months "
          f"({spend['months'] / 12:.1f} years), interest ${spend['interest']:,.0f}")

    wide = [("Student loan", 5000.0, 0.04), ("Payday/card", 10000.0, 0.35)]
    for bud in (500.0, 850.0):
        a = schedule([1, 0], budget=bud, debts=wide)
        s = schedule([0, 1], budget=bud, debts=wide)
        print(f"Wide-gap example ($5k@4%, $10k@35%) at ${bud:.0f}/mo: avalanche ${a['interest']:,.0f} "
              f"in {a['months']} mo, snowball ${s['interest']:,.0f} in {s['months']} mo, "
              f"cost of snowball ${s['interest'] - a['interest']:,.0f}")

    rng = np.random.default_rng(SEED)
    fa = finish_rate(av, rng)
    fs = finish_rate(sn, rng)
    print(f"\n=== Behaviour: {N:,} borrowers per plan, seed {SEED} (parameters are guesses) ===")
    print(f"Avalanche finished: {fa:.1%}")
    print(f"Snowball finished:  {fs:.1%}")
    print(f"Snowball relative lift: {fs / fa - 1:+.0%}")


if __name__ == "__main__":
    main()
