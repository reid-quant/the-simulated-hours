"""
The Simulated Hours - Episode 04: How One $50,000 Car Costs You $400,000.

Three drivers, age 25 to 65, same car money every year:
  NEW   : buys a new $50,000 car on a loan and trades it in every 5 years.
  LEASE : leases a new car on 3-year leases, forever.
  USED  : buys a 5-year-old car and drives it until it dies.
Every year all three get the same car budget: whatever the most expensive
driver spends that year. Whatever a driver's car doesn't eat goes into a broad
index fund. At 65 we compare fund (after tax) plus the value of the car owned.
Fuel, parking and registration are left out because they are the same for all.

History engine: block bootstrap of real US years 1976-2022, keeping each
year's stock return and inflation together (same engine as Episode 02).

Data: data/shiller_sp500_monthly.csv, a copy of github.com/datasets/s-and-p-500
(Shiller monthly price, dividend and CPI).

Usage:  python sim.py        (hero numbers)
        python sim.py v      (also prints every stress test from the video)
"""
import csv
import os
import sys
import numpy as np

# ---------------- inputs (as of 22 Nov 2026) ----------------
NEW_PRICE    = 50_000    # KBB average new-car price was $51,109 in Oct 2026; rounded to the title
DEP_5YR      = 0.418     # iSeeCars 2026: average car loses 41.8% in 5 years
TRADE_HAIRCUT = 0.10     # trade-in pays 10% under used retail (assumption)
SALES_TAX    = 0.07      # tax + fees on price net of trade-in (assumption)
NEW_APR      = 0.070     # Edmunds Q3 2026 average new-car APR
USED_APR     = 0.106     # Edmunds Q3 2026 average used-car APR
LOAN_YEARS   = 5
FIRST_DOWN   = 5_000     # cash down on everyone's first car (assumption)
LEASE_MONTH  = 617       # Experian Q2 2026 average new lease payment
LEASE_START  = 3_000     # due at signing, each 3-year lease (assumption)
INS_NEW      = 2_098     # AAA Your Driving Costs 2026, full coverage, new car
INS_USED     = 1_680     # 20% less on an older car (assumption)
MAINT_NEW    = 1_760     # AAA 2026: 11.73 cents a mile x 15,000 miles (ages 1-5)
MAINT_LEASE  = 1_200     # ages 1-3, mostly under warranty (assumption)
MAINT_6_10   = 2_400     # assumption, shaped on Consumer Reports' age curve
MAINT_11_15  = 3_300     # assumption
MAINT_16UP   = 4_000     # assumption
BIG_REPAIR   = 4_500     # engine / transmission class repair (assumption)
BIG_ODDS     = 0.10      # chance per year once the car is older than 10 (assumption)
DEATH_AGES   = (13, 18)  # the used car dies at a random age in this range (assumption)
SCRAP        = 1_000     # what a dead car fetches
OLD_DECAY    = 0.88      # value keeps 88% a year after age 5 (assumption)
FUND_FEE     = 0.0005
CAP_GAINS    = 0.15
YEARS        = 40
N_RUNS       = 20_000
BLOCK        = 5
SEED         = 20261122


def load_history(sp_path):
    sp = {}
    with open(sp_path, newline="") as f:
        for r in csv.DictReader(f):
            if r["Date"][5:7] == "12":
                sp[int(r["Date"][:4])] = (float(r["SP500"]), float(r["Dividend"]),
                                          float(r["Consumer Price Index"]))
    rows = []
    for y in range(1976, 2023):
        p0, _, c0 = sp[y - 1]
        p1, d1, c1 = sp[y]
        rows.append(((p1 + d1) / p0 - 1, c1 / c0 - 1))
    return np.array(rows)                       # (47, 2): stock total return, inflation


def draw_paths(hist, years, n, rng):
    T = len(hist)
    n_blocks = -(-years // BLOCK)
    starts = rng.integers(0, T, size=(n, n_blocks))
    idx = (starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % T
    return hist[idx.reshape(n, -1)[:, :years]]


def loan_schedule(amount, apr, years):
    """Yearly payment and year-end balances for a fixed loan (amount can be an array)."""
    m = apr / 12
    pmt = amount * m / (1 - (1 + m) ** (-12 * years))
    f = (1 + m) ** 12
    bal, bals = amount, []
    for _ in range(years):
        bal = bal * f - pmt * (f - 1) / m
        bals.append(bal)
    return pmt * 12, bals


def value_share(age):
    """Used retail value as a share of today's new price."""
    if age <= 5:
        return 1 - DEP_5YR * age / 5 if age > 0 else 1.0
    return (1 - DEP_5YR) * OLD_DECAY ** (age - 5)


def new_driver(cpi, noise, keep=5, loan_years=LOAN_YEARS, price=NEW_PRICE, n_cars=None):
    """Buys new and trades in every `keep` years. Returns (cost[n,Y], end_equity[n], state)."""
    n = cpi.shape[0]
    cost = np.zeros((n, YEARS))
    pay = np.zeros((n, YEARS + 12))
    owed = np.zeros(n)                          # balance still owed on the old loan at trade-in
    bal_track = {}
    bought = 0
    t = 0
    last_buy = 0
    while t < YEARS and (n_cars is None or bought < n_cars):
        p = price * cpi[:, t]
        trade = value_share(keep) * (1 - TRADE_HAIRCUT) * p if t > 0 else 0.0
        down = FIRST_DOWN if t == 0 else 0.0
        need = p + SALES_TAX * (p - trade) - trade - down + owed
        yearly, bals = loan_schedule(need, NEW_APR, loan_years)
        pay[:, t:] = 0                           # old loan is paid off / rolled in
        pay[:, t:t + loan_years] = yearly[:, None] if np.ndim(yearly) else yearly
        cost[:, t] += down
        owed = bals[keep - 1] if keep < loan_years else np.zeros(n)
        bal_track = {t + k + 1: bals[k] for k in range(loan_years)}
        last_buy = t
        bought += 1
        t += keep
    stop = t if n_cars is not None else YEARS    # year the driver hands over to another plan
    for y in range(min(stop, YEARS)):
        age = y - (y // keep) * keep + 1
        maint = MAINT_NEW if age <= 5 else (MAINT_6_10 if age <= 10 else MAINT_11_15)
        cost[:, y] += pay[:, y] + (INS_NEW if age <= 5 else INS_USED) * cpi[:, y] \
            + maint * cpi[:, y] * noise[:, y]
    end_age = YEARS - last_buy
    debt = bal_track.get(YEARS, 0.0)
    equity = value_share(end_age) * (1 - TRADE_HAIRCUT) * price * cpi[:, -1] - debt
    return cost, equity, stop


def lease_driver(cpi, noise):
    n = cpi.shape[0]
    cost = np.zeros((n, YEARS))
    for t in range(0, YEARS, 3):
        c0 = cpi[:, t]
        cost[:, t] += LEASE_START * c0
        for y in range(t, min(t + 3, YEARS)):
            cost[:, y] += LEASE_MONTH * 12 * (1 + SALES_TAX) * c0
    cost += INS_NEW * cpi + MAINT_LEASE * cpi * noise
    return cost, np.zeros(n)


def used_driver(cpi, noise, rng, start=0, first_trade=None, repair_mult=1.0,
                death_ages=DEATH_AGES, buy_age=5):
    """Buys a `buy_age`-year-old car, drives it until it dies. First car on a loan, then cash."""
    n = cpi.shape[0]
    cost = np.zeros((n, YEARS))
    age = np.zeros(n, dtype=int)                 # age of current car at start of year
    death = np.zeros(n, dtype=int)
    need_car = np.ones(n, dtype=bool)
    loan_pay = np.zeros((n, YEARS + 6))
    for y in range(start, YEARS):
        c = cpi[:, y]
        if need_car.any():
            p = value_share(buy_age) * NEW_PRICE * c
            old = np.full(n, SCRAP) * c
            if y == start and first_trade is not None:
                old = first_trade                # trading in the car from a previous plan
            if y == 0:
                amt = p * (1 + SALES_TAX) - FIRST_DOWN
                yearly, _ = loan_schedule(amt, USED_APR, LOAN_YEARS)
                loan_pay[:, :LOAN_YEARS] = yearly[:, None]
                cost[:, 0] += FIRST_DOWN
            else:
                cost[need_car, y] += (p * (1 + SALES_TAX) - old)[need_car]
            age[need_car] = buy_age
            death[need_car] = rng.integers(death_ages[0], death_ages[1] + 1, size=need_car.sum())
            need_car[:] = False
        a = age + 1                              # age during this year
        maint = np.where(a <= 5, MAINT_NEW, np.where(a <= 10, MAINT_6_10,
                np.where(a <= 15, MAINT_11_15, MAINT_16UP))) * repair_mult
        big = (rng.random(n) < BIG_ODDS) & (a > 10)
        cost[:, y] += loan_pay[:, y] + INS_USED * c + maint * c * noise[:, y] \
            + big * BIG_REPAIR * repair_mult * c
        age = a
        need_car = age >= death
    val = np.array([value_share(x) for x in range(0, 40)])[np.clip(age, 0, 39)]
    equity = np.where(need_car, SCRAP, val * (1 - TRADE_HAIRCUT) * NEW_PRICE) * cpi[:, -1]
    return cost, equity


def simulate(hist, n=N_RUNS, seed=SEED, stock_cut=0.0, invest_share=1.0, **kw):
    """Returns dict of end wealth in today's dollars for each driver, plus cost arrays."""
    rng = np.random.default_rng(seed)
    paths = draw_paths(hist, YEARS, n, rng)
    stock = paths[:, :, 0] - FUND_FEE - stock_cut
    infl = paths[:, :, 1]
    cpi_end = np.cumprod(1 + infl, axis=1)
    cpi = np.concatenate([np.ones((n, 1)), cpi_end[:, :-1]], axis=1)   # price level at start of year
    noise = rng.lognormal(-0.06, 0.35, size=(n, YEARS))                # repair-bill luck, mean ~1

    costs, equity = {}, {}
    costs["new"], equity["new"], _ = new_driver(cpi, noise)
    costs["lease"], equity["lease"] = lease_driver(cpi, noise)
    costs["used"], equity["used"] = used_driver(
        cpi, noise, rng, repair_mult=kw.get("repair_mult", 1.0),
        death_ages=kw.get("death_ages", DEATH_AGES))

    # optional extra drivers for the twists
    if kw.get("keep15"):                        # buys new, keeps each car 15 years
        costs["keep"], equity["keep"], _ = new_driver(cpi, noise, keep=kw["keep15"])
    if kw.get("one_car"):                       # one new car at 25, then the used plan
        c1, _, stop = new_driver(cpi, noise, n_cars=1)
        trade = value_share(5) * (1 - TRADE_HAIRCUT) * NEW_PRICE * cpi[:, stop]
        c2, e2 = used_driver(cpi, noise, rng, start=stop, first_trade=trade)
        costs["one"], equity["one"] = c1 + c2, e2

    budget = np.max(np.stack([costs[k] for k in ("new", "lease", "used")]), axis=0)
    out = {}
    for k in costs:
        add = np.clip(budget - costs[k], 0, None)
        short = np.clip(costs[k] - budget, 0, None)      # only the twist drivers can overshoot
        if k == "used" and invest_share < 1:             # she invests only a share of what she
            base = budget - costs["new"]                 # saves versus the new-car driver
            add = base + invest_share * (add - base)
        port, basis = np.zeros(n), np.zeros(n)
        for t in range(YEARS):
            g = 1 + stock[:, t]
            port = port * g + (add[:, t] - short[:, t]) * np.sqrt(g)
            basis += add[:, t] - short[:, t]
        after = port - CAP_GAINS * np.clip(port - basis, 0, None)
        out[k] = (after + equity[k]) / cpi_end[:, -1]
    out["_costs"] = {k: (v / cpi).mean(axis=0) for k, v in costs.items()}   # real, mean per year
    out["_equity"] = {k: np.median(v / cpi_end[:, -1]) for k, v in equity.items()}
    return out


def money(x):
    return f"${x:,.0f}"


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    hist = load_history(os.path.join(here, "data", "shiller_sp500_monthly.csv"))
    verbose = len(sys.argv) > 1 and sys.argv[1] == "v"
    r = simulate(hist, keep15=15, one_car=True)
    g_new = r["used"] - r["new"]
    g_lease = r["used"] - r["lease"]
    c = r["_costs"]

    print("HERO NUMBERS (20,000 runs, age 25 to 65, today's dollars)")
    print(f"1. Used driver ends ahead of the new-every-5 driver by a median {money(np.median(g_new))}"
          f"  (ahead by $400K+ in {100*np.mean(g_new >= 400_000):.0f} of 100)")
    print(f"2. Used driver ends ahead of the lease-forever driver by a median {money(np.median(g_lease))}")
    print(f"3. Average yearly car cost: new {money(c['new'].mean())}, lease {money(c['lease'].mean())}, "
          f"used {money(c['used'].mean())}  -> new costs {money((c['new'].mean()-c['used'].mean())/12)} a month more")
    print(f"4. Twist - buy new but keep it 15 years: used driver's lead shrinks to "
          f"{money(np.median(r['used'] - r['keep']))}")
    print(f"   Same new car, kept 15 years instead of 5: worth {money(np.median(r['keep'] - r['new']))} by 65")
    print(f"5. ONE new car at 25, then used for life: costs {money(np.median(r['used'] - r['one']))} by 65")
    lazy = simulate(hist, invest_share=0.0)
    half = simulate(hist, invest_share=0.5)
    print(f"6. Used driver spends what she saves: lead is {money(np.median(lazy['used'] - lazy['new']))}; "
          f"invests half: {money(np.median(half['used'] - half['new']))}")

    if verbose:
        print("\n--- detail ---")
        for k in ("new", "lease", "used", "keep", "one"):
            print(f"{k:8s} median wealth at 65 {money(np.median(r[k]))}   mean yearly cost {money(c[k].mean())}")
        print(f"gap used-new p10/p50/p90: {[money(x) for x in np.percentile(g_new,[10,50,90])]}")
        print(f"gap used-lease p10/p50/p90: {[money(x) for x in np.percentile(g_lease,[10,50,90])]}")
        print(f"used ahead of new in {100*np.mean(g_new>0):.1f} of 100; of lease in {100*np.mean(g_lease>0):.1f}")
        print(f"new ahead of lease by median {money(np.median(r['new']-r['lease']))}; "
              f"new beats lease in {100*np.mean(r['new']>r['lease']):.0f} of 100")
        print(f"lease gap $400K+: {100*np.mean(g_lease>=400_000):.0f} of 100; $1M+: {100*np.mean(g_lease>=1_000_000):.0f}")
        m = NEW_APR / 12; a1 = NEW_PRICE * (1 + SALES_TAX) - FIRST_DOWN
        tr = value_share(5) * (1 - TRADE_HAIRCUT) * NEW_PRICE
        a2 = NEW_PRICE + SALES_TAX * (NEW_PRICE - tr) - tr
        mu = USED_APR / 12; u1 = value_share(5) * NEW_PRICE * (1 + SALES_TAX) - FIRST_DOWN
        print(f"new loan #1 {money(a1)} -> {money(a1*m/(1-(1+m)**-60))}/mo; later loans {money(a2)} -> {money(a2*m/(1-(1+m)**-60))}/mo; "
              f"trade-in {money(tr)}; used price {money(value_share(5)*NEW_PRICE)}; used loan {money(u1)} -> {money(u1*mu/(1-(1+mu)**-60))}/mo; "
              f"lease with tax {money(LEASE_MONTH*(1+SALES_TAX))}/mo")
        print(f"depreciation per new car {money(NEW_PRICE-tr)}; x8 cars {money(8*(NEW_PRICE-tr))}")
        print(f"keep15 vs new p10/p50/p90: {[money(x) for x in np.percentile(r['keep']-r['new'],[10,50,90])]}; "
              f"$400K+ in {100*np.mean(r['keep']-r['new']>=400_000):.0f} of 100")
        print('end car equity (median, today $):', {k: round(v) for k, v in r['_equity'].items()})
        print(f"used vs new, share of futures with lead $250K+: {100*np.mean(g_new>=250_000):.0f}; $1M+: {100*np.mean(g_new>=1_000_000):.0f}")
        print(f"ONE new car at 25, then used forever: costs {money(np.median(r['used']-r['one']))} by 65 "
              f"(p10/p90 {[money(x) for x in np.percentile(r['used']-r['one'],[10,90])]})")
        print(f"first 5 years, real cost: new {money(c['new'][:5].sum())}, used {money(c['used'][:5].sum())}, "
              f"lease {money(c['lease'][:5].sum())}")
        print(f"40-year real cost totals: new {money(c['new'].sum())}, lease {money(c['lease'].sum())}, used {money(c['used'].sum())}")
        for cut in (0.02, 0.04):
            s = simulate(hist, stock_cut=cut)
            print(f"stocks -{cut:.0%}/yr: used-new {money(np.median(s['used']-s['new']))}, "
                  f"used-lease {money(np.median(s['used']-s['lease']))}")
        for rm in (1.5, 2.0, 3.0):
            s = simulate(hist, repair_mult=rm)
            print(f"old-car repairs x{rm}: used-new {money(np.median(s['used']-s['new']))}, "
                  f"used ahead in {100*np.mean(s['used']>s['new']):.0f} of 100, "
                  f"used-lease {money(np.median(s['used']-s['lease']))}")
        s = simulate(hist, death_ages=(10, 12))
        print(f"used car dies young (age 10-12): used-new {money(np.median(s['used']-s['new']))}")
        s = simulate(hist, repair_mult=2.0, death_ages=(10, 12))
        print(f"repairs x2 AND dies young: used-new {money(np.median(s['used']-s['new']))}, "
              f"ahead in {100*np.mean(s['used']>s['new']):.0f} of 100")
        for sd in (1, 2, 3):
            s = simulate(hist, seed=sd)
            print(f"seed {sd}: used-new {money(np.median(s['used']-s['new']))}, used-lease {money(np.median(s['used']-s['lease']))}")
        print(f"history: {len(hist)} yrs, mean stock {hist[:,0].mean():.3f}, cpi {hist[:,1].mean():.3f}")
