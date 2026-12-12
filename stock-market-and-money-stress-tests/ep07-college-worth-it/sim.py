"""
The Simulated Hours - Episode 07: Is College Still Worth It? (Simulated Across 50 Careers)

One 18-year-old, two lives, 20,000 times:
  DEGREE   : enrols in a four-year degree that costs $120,000 (all of it borrowed),
             earns nothing for four years, then tries to land one of 25 degree careers.
  NO DEGREE: starts work at 18 in one of 25 trades / no-degree careers.
Each run draws one degree career and one no-degree career for the same person, the
person's own luck, whether they finish, whether they land a degree-level job, and
then adds up take-home pay (after federal tax, payroll tax and loan payments) from
18 to 65 in today's dollars.

The no-degree life has its own risk: an apprentice who does not finish the
apprenticeship falls back to the average high-school paycheck.

Stress tests: AI wage compression in exposed careers, loan interest, price of the
degree, finishing odds, what a half-finished degree is worth, trades wearing out
early, and money having a time value.

No data files needed: every input is in this file.
Usage:  python sim.py        (hero numbers)
        python sim.py v      (also prints every stress test)
"""
import sys
import numpy as np

# ---------------- inputs (as of 22 Nov 2026) ----------------
# Median annual pay, BLS Occupational Outlook Handbook, May 2025 wage data.
# AI tier (H / M / L) and the landing tier (how hard the first degree-level job is to get)
# are my own classification; see the README for what they lean on.
#            career                                median   AI   landing tier
DEGREE = [("Software developers",                 134_040, "H", "tech"),
          ("Data scientists",                     120_230, "H", "tech"),
          ("Computer systems analysts",           105_850, "H", "tech"),
          ("Electrical engineers",                125_040, "M", "tech"),
          ("Mechanical engineers",                104_110, "M", "tech"),
          ("Industrial engineers",                102_440, "M", "tech"),
          ("Civil engineers",                     100_840, "M", "tech"),
          ("Construction managers",               114_990, "L", "tech"),
          ("Registered nurses",                    97_550, "L", "tech"),
          ("Accountants and auditors",             83_680, "H", "tech"),
          ("High school teachers",                 72_040, "L", "tech"),
          ("Elementary school teachers",           63_820, "L", "tech"),
          ("Financial analysts",                  103_570, "H", "biz"),
          ("Personal financial advisors",         105_070, "M", "biz"),
          ("Management analysts",                 101_860, "M", "biz"),
          ("Insurance underwriters",               81_370, "H", "biz"),
          ("Market research analysts",             78_760, "H", "biz"),
          ("Loan officers",                        76_690, "M", "biz"),
          ("Human resources specialists",          75_940, "M", "biz"),
          ("Technical writers",                    90_390, "H", "media"),
          ("Editors",                              77_920, "H", "media"),
          ("Public relations specialists",         74_750, "M", "media"),
          ("Graphic designers",                    62_960, "H", "media"),
          ("News reporters",                       62_200, "H", "media"),
          ("Social workers",                       61_780, "L", "media")]

#            career                                median   AI   apprenticeship trade?
NODEG = [("Elevator installers",                  109_910, "L", True),
         ("Power-line installers",                 95_320, "L", True),
         ("Aircraft mechanics",                    80_180, "L", True),
         ("Industrial machinery mechanics",        64_100, "L", True),
         ("Wind turbine technicians",              64_120, "L", True),
         ("Plumbers",                              63_800, "L", True),
         ("Electricians",                          63_190, "L", True),
         ("Diesel mechanics",                      61_770, "L", True),
         ("HVAC mechanics",                        61_010, "L", True),
         ("Carpenters",                            60_580, "L", True),
         ("Equipment operators",                   59_600, "L", True),
         ("Truck drivers",                         58_640, "L", True),
         ("Welders",                               53_750, "L", True),
         ("Solar installers",                      53_140, "L", True),
         ("Auto mechanics",                        50_620, "L", True),
         ("Police officers",                       77_310, "L", False),
         ("Licensed practical nurses",             64_400, "L", False),
         ("Firefighters",                          59_280, "L", False),
         ("Real estate agents",                    57_400, "M", False),
         ("Bookkeeping clerks",                    50_670, "H", False),
         ("Administrative assistants",             48_310, "H", False),
         ("Construction laborers",                 46_680, "L", False),
         ("Customer service reps",                 44_770, "H", False),
         ("Cooks",                                 36_640, "L", False),
         ("Retail sales workers",                  35_560, "L", False)]

DEGREE_COST   = 120_000   # about 4 x College Board's 2025-26 in-state public budget ($30,990)
SCHOOL_YEARS  = 4
LOAN_APR      = 0.084     # blend: $31K federal undergrad at 6.52%, $65K Parent PLUS at 9.07%, $24K private at 9% (private rate assumed)
LOAN_YEARS    = 10
INFLATION     = 0.025     # assumption; only matters for the fixed loan payment
P_FINISH      = 0.671     # NSC, fall 2019 full-time starters, credential within six years
DROP_AFTER    = ((1, 2, 3), (0.45, 0.30, 0.25))   # years enrolled before leaving (assumption)
P_UNDER       = {"tech": 0.27, "biz": 0.48, "media": 0.60}   # first job is not degree-level; averages 41% (NY Fed: 42.5%)
P_STUCK       = 0.73      # Strada / Burning Glass: still underemployed ten years on
UNSTUCK_AFTER = 3         # years before the rest move up (assumption)
HS_PAY        = 966 * 52          # BLS 2025 median for a high-school diploma, full-time ($50,232 a year)
UNDER_PAY     = HS_PAY * 1.25     # Strada: underemployed graduates earn about 25% more than high-school graduates
P_TRADE_QUIT  = 0.45      # leaves the apprenticeship before finishing (construction apprentices 2012-2023:
                          # 40% cancelled, 25% completed, 35% still in progress); then works at HS_PAY
U_YOUNG       = {"deg": 0.055, "non": 0.075}   # under 28: NY Fed 5.2-5.7% for graduates; 7.5% for the rest is assumed
U_ADULT       = {"deg": 0.028, "non": 0.043}   # BLS Education Pays 2025
SIGMA         = 0.33      # spread of pay inside one career (assumption, shaped on BLS 10th-90th percentile pay)
RHO           = 0.6       # how much of a person's luck carries across both lives (assumption)
N_RUNS        = 20_000
SEED          = 20261122
AGES          = np.arange(18, 65)          # 47 working years, 18 through 64

# AI stress test: pay cut in exposed careers, phased in over ten years from today, then permanent.
AI_CASES = {"none":     dict(H=0.00, M=0.00, under=0.00),
            "moderate": dict(H=0.15, M=0.075, under=0.10),
            "severe":   dict(H=0.30, M=0.15, under=0.20),
            "extreme":  dict(H=0.50, M=0.25, under=0.30)}

# 2026 federal income tax, single filer (IRS Rev. Proc. 2025-32), plus 7.65% payroll tax.
STD_DED  = 16_100
BRACKETS = [(12_400, .10), (50_400, .12), (105_700, .22), (201_775, .24),
            (256_225, .32), (640_600, .35), (np.inf, .37)]


def tax(gross):
    taxable = np.clip(gross - STD_DED, 0, None)
    owed, lo = np.zeros_like(gross, dtype=float), 0.0
    for hi, rate in BRACKETS:
        owed += rate * np.clip(np.minimum(taxable, hi) - lo, 0, None)
        lo = hi
    return owed + 0.0765 * gross


def curve(x, kind):
    """Pay as a share of the career's median, by years of experience (assumption)."""
    x = np.asarray(x, dtype=float)
    if kind == "deg":       # 65% at entry -> median at 10 years -> 125% at 25 years
        return np.interp(x, [0, 10, 25], [0.65, 1.00, 1.25])
    if kind == "trade":     # apprentice scale for four years -> median at 10 -> 112% at 22
        return np.interp(x, [0, 1, 2, 3, 4, 10, 22], [0.50, 0.58, 0.66, 0.75, 0.82, 1.00, 1.12])
    return np.interp(x, [0, 14, 25], [0.60, 1.00, 1.08])   # other no-degree work, starting at 18


def loan_payments(years_borrowed, cost_per_year, apr, term):
    """Real (today's dollars) loan payment for each age 18..64, plus the first monthly payment."""
    bal = 0.0
    for j in range(years_borrowed):
        bal = (bal + cost_per_year * (1 + INFLATION) ** j) * (1 + apr)
    m = apr / 12
    monthly = bal * m / (1 - (1 + m) ** (-12 * term)) if apr > 0 else bal / (12 * term)
    out = np.zeros(len(AGES))
    for k in range(term):
        y = years_borrowed + k
        if y < len(AGES):
            out[y] = 12 * monthly / (1 + INFLATION) ** (y + 0.5)
    return out, monthly, bal


def simulate(n=N_RUNS, seed=SEED, ai="none", cost=DEGREE_COST, apr=LOAN_APR, term=LOAN_YEARS,
             p_finish=P_FINISH, under_scale=1.0, fifth_year=0.0, trade_stop=None,
             trade_pay=1.0, deg_cut=0.0, discount=0.0, school_years=SCHOOL_YEARS,
             trade_quit=P_TRADE_QUIT, average_hs=False, dropout_bonus=0.0):
    rng = np.random.default_rng(seed)
    case = AI_CASES[ai]
    T = len(AGES)
    t = np.arange(T)
    phase = np.minimum(1.0, (t + 1) / 10)                     # AI phase-in from today

    d_med = np.array([c[1] for c in DEGREE], float)
    d_ai = np.array([case.get(c[2], 0.0) for c in DEGREE])
    d_under = np.array([P_UNDER[c[3]] for c in DEGREE]) * under_scale \
        + np.array([case["under"] if c[2] == "H" else 0.0 for c in DEGREE])
    n_med = np.array([c[1] for c in NODEG], float)
    n_ai = np.array([case.get(c[2], 0.0) for c in NODEG])
    n_trade = np.array([c[3] for c in NODEG])

    cd = rng.integers(0, len(DEGREE), n)
    cn = rng.integers(0, len(NODEG), n)
    z = rng.standard_normal(n)
    luck_d = np.exp(SIGMA * (RHO * z + np.sqrt(1 - RHO ** 2) * rng.standard_normal(n)))
    luck_n = np.exp(SIGMA * (RHO * z + np.sqrt(1 - RHO ** 2) * rng.standard_normal(n)))
    finish = rng.random(n) < p_finish
    drop_k = rng.choice(DROP_AFTER[0], size=n, p=DROP_AFTER[1])
    extra = (rng.random(n) < fifth_year) & finish             # takes a fifth year
    under0 = (rng.random(n) < np.clip(d_under[cd], 0, 0.95)) & finish
    stuck = under0 & (rng.random(n) < P_STUCK)
    late = under0 & ~stuck
    quit_trade = n_trade[cn] & (rng.random(n) < trade_quit)   # same person, same outcome in both lives

    def nodeg_pay(start):
        """Gross pay in the drawn no-degree career for people who start at year index `start`."""
        x = t[None, :] - start[:, None]
        tr = n_trade[cn][:, None]
        f = np.where(tr, curve(x, "trade"), curve(x, "other"))
        pay = n_med[cn][:, None] * np.where(tr, trade_pay, 1.0) * f * luck_n[:, None]
        pay = pay * (1 - n_ai[cn][:, None] * phase[None, :])
        fallback = HS_PAY * curve(x, "other") * luck_n[:, None]
        pay = np.where(quit_trade[:, None] | average_hs, fallback, pay)
        u = np.where(AGES[None, :] < 28, U_YOUNG["non"], U_ADULT["non"])
        pay = pay * (1 - u) * (x >= 0)
        if trade_stop is not None:
            pay = np.where(tr & ~quit_trade[:, None] & (AGES[None, :] >= trade_stop), 0.0, pay)
        return pay

    # ---- life B: no degree, working from 18 ----
    gross_b = nodeg_pay(np.zeros(n, dtype=int))
    net_b = gross_b - tax(gross_b)

    # ---- life A: enrol ----
    grad_idx = school_years + extra.astype(int)
    start = np.where(finish, grad_idx, drop_k)
    x = t[None, :] - start[:, None]
    u_deg = np.where(AGES[None, :] < 28, U_YOUNG["deg"], U_ADULT["deg"])
    ai_d = 1 - d_ai[cd][:, None] * phase[None, :]
    deg_job = d_med[cd][:, None] * (1 - deg_cut) * curve(x, "deg") * luck_d[:, None] * ai_d * (1 - u_deg)
    late_x = x - UNSTUCK_AFTER                                 # moved up late: starts the ladder late
    deg_late = d_med[cd][:, None] * (1 - deg_cut) * curve(late_x, "deg") * luck_d[:, None] * ai_d * (1 - u_deg)
    under_job = UNDER_PAY * curve(x, "other") * luck_d[:, None] * (1 - u_deg)
    gross_a = np.where(stuck[:, None], under_job,
              np.where(late[:, None], np.where(late_x >= 0, deg_late, under_job), deg_job))
    gross_a = np.where(finish[:, None], gross_a, nodeg_pay(drop_k) * (1 + dropout_bonus))
    gross_a = gross_a * (x >= 0)

    per_year = cost / school_years
    loan = np.zeros((n, T))
    first_pay = {}
    for k in sorted(set(np.unique(start).tolist())):
        sched, monthly, _ = loan_payments(int(k), per_year, apr, term)
        loan[start == k] = sched
        first_pay[int(k)] = monthly
    net_a = gross_a - tax(gross_a) - loan

    disc = (1 + discount) ** (-t)
    cum_a = np.cumsum(net_a * disc, axis=1)
    cum_b = np.cumsum(net_b * disc, axis=1)
    gap = cum_a[:, -1] - cum_b[:, -1]
    behind = cum_a < cum_b
    last_behind = np.where(behind.any(axis=1), T - 1 - np.argmax(behind[:, ::-1], axis=1), -1)
    even_age = np.where(gap >= 0, AGES[0] + last_behind + 2, np.nan)   # age by which A is ahead for good
    landed = finish & ~stuck
    return dict(gap=gap, cum_a=cum_a, cum_b=cum_b, finish=finish, stuck=stuck, late=late,
                landed=landed, cd=cd, cn=cn, quit_trade=quit_trade, even_age=even_age, first_pay=first_pay,
                net_a=net_a, net_b=net_b, gross_a=gross_a, gross_b=gross_b, loan=loan)


def wins(r, mask=None):
    g = r["gap"] if mask is None else r["gap"][mask]
    return 100 * np.mean(g > 0)


def money(x):
    return f"${x:,.0f}"


def matchups():
    """625 head-to-heads with no luck: finishes in four years and lands the job vs the no-degree career."""
    T = len(AGES)
    t = np.arange(T)
    loan, _, _ = loan_payments(SCHOOL_YEARS, DEGREE_COST / SCHOOL_YEARS, LOAN_APR, LOAN_YEARS)
    u_d = np.where(AGES < 28, U_YOUNG["deg"], U_ADULT["deg"])
    u_n = np.where(AGES < 28, U_YOUNG["non"], U_ADULT["non"])
    life_d = []
    for name, med, _, _ in DEGREE:
        x = t - SCHOOL_YEARS
        g = med * curve(x, "deg") * (1 - u_d) * (x >= 0)
        life_d.append((g - tax(g) - loan).sum())
    life_n = []
    for name, med, _, trade in NODEG:
        g = med * curve(t, "trade" if trade else "other") * (1 - u_n)
        life_n.append((g - tax(g)).sum())
    return np.array(life_d), np.array(life_n)


if __name__ == "__main__":
    verbose = len(sys.argv) > 1
    r = simulate()
    g = r["gap"]
    sched, monthly, bal = loan_payments(SCHOOL_YEARS, DEGREE_COST / SCHOOL_YEARS, LOAN_APR, LOAN_YEARS)
    b = 0.0
    for j in range(SCHOOL_YEARS):
        b = (b + DEGREE_COST / SCHOOL_YEARS) * (1 + LOAN_APR)
    m = LOAN_APR / 12
    pay_today = b * m / (1 - (1 + m) ** (-12 * LOAN_YEARS))
    head_start = r["net_b"][:, :SCHOOL_YEARS].sum(axis=1)

    print("HERO NUMBERS (20,000 lifetimes, age 18 to 65, take-home pay in today's dollars)")
    print(f"1. The degree life finishes ahead in {wins(r):.0f} of 100.  Median gap {money(np.median(g))} "
          f"(10th-90th percentile {money(np.percentile(g, 10))} to {money(np.percentile(g, 90))})")
    print(f"2. Finish AND land a degree-level job ({100*r['landed'].mean():.0f} of 100 who enrol): ahead in "
          f"{wins(r, r['landed']):.0f} of 100, median {money(np.median(g[r['landed']]))}")
    print(f"   Finish but stay underemployed ({100*r['stuck'].mean():.0f} of 100): ahead in {wins(r, r['stuck']):.0f} of 100, "
          f"median {money(np.median(g[r['stuck']]))}")
    print(f"   Start but don't finish ({100*(~r['finish']).mean():.0f} of 100): ahead in {wins(r, ~r['finish']):.0f} of 100, "
          f"median {money(np.median(g[~r['finish']]))}")
    print(f"3. Loan: {money(b)} owed at graduation, {money(pay_today)} a month for ten years. "
          f"The four-year head start is worth {money(np.median(head_start))} of take-home pay.")
    ea = r["even_age"][r["landed"] & (g > 0)]
    print(f"4. Graduates who land the job and win pull ahead for good at a median age of {np.nanmedian(ea):.0f}")
    for name in ("moderate", "severe", "extreme"):
        s = simulate(ai=name)
        print(f"5. AI {name}: degree ahead in {wins(s):.0f} of 100, median gap {money(np.median(s['gap']))}")
    free = simulate(cost=0.0)
    r14 = simulate(apr=0.14)
    r65 = simulate(apr=0.0652)
    print(f"6. Price and interest: free degree -> ahead in {wins(free):.0f} of 100; loan at 6.52% -> {wins(r65):.1f}; "
          f"loan at 14% -> {wins(r14):.1f}")
    ld, ln = matchups()
    w = (ld[:, None] > ln[None, :])
    some = simulate(dropout_bonus=0.10)
    print(f"7. The shakiest assumption - a half-finished degree adds nothing to pay. Give it +10% (the raw BLS gap): "
          f"degree ahead in {wins(some):.0f} of 100")
    print(f"8. Head-to-heads, graduate who lands the job vs the no-degree career, no luck: degree wins {w.sum()} of {w.size}")

    if verbose:
        print("\n--- detail ---")
        print(f"mean degree-career median {money(np.mean([c[1] for c in DEGREE]))}; no-degree {money(np.mean([c[1] for c in NODEG]))}; "
              f"underemployed base {money(UNDER_PAY)}; avg landing miss {np.mean([P_UNDER[c[3]] for c in DEGREE]):.3f}")
        print(f"balance at graduation with tuition inflation {money(bal)}, first payment {money(monthly)}/mo; "
              f"flat-price balance {money(b)}, {money(pay_today)}/mo, total repaid {money(pay_today*120)}")
        print(f"gap percentiles 10/25/50/75/90: {[money(v) for v in np.percentile(g,[10,25,50,75,90])]}")
        print(f"gap >= $500K in {100*np.mean(g>=500_000):.0f} of 100; >= $1M in {100*np.mean(g>=1_000_000):.0f}; "
              f"<= -$250K in {100*np.mean(g<=-250_000):.0f}")
        print(f"median lifetime take-home: degree life {money(np.median(r['cum_a'][:,-1]))}, no-degree life {money(np.median(r['cum_b'][:,-1]))}")
        for age in (22, 26, 30, 35, 40, 50):
            i = age - 18 - 1
            d = r["cum_a"][:, i] - r["cum_b"][:, i]
            print(f"  by birthday {age}: degree life ahead in {100*np.mean(d>0):.0f} of 100, median gap {money(np.median(d))}; "
                  f"landed-only median {money(np.median(d[r['landed']]))}")
        print(f"break-even age (landed winners) 25/50/75th pct: {np.nanpercentile(ea,[25,50,75])}")
        ea_all = r["even_age"][g > 0]
        print(f"break-even age (all winners) median {np.nanmedian(ea_all):.0f}")
        print(f"shares: finish {100*r['finish'].mean():.1f}, landed {100*r['landed'].mean():.1f}, stuck {100*r['stuck'].mean():.1f}, "
              f"late {100*r['late'].mean():.1f}")
        print(f"late movers ahead in {wins(r, r['late']):.0f} of 100; on-time landers {wins(r, r['finish'] & ~r['stuck'] & ~r['late']):.0f}")
        trade_mask = np.array([c[3] for c in NODEG])[r["cn"]]
        print(f"vs the 15 trades only: degree ahead in {wins(r, trade_mask):.0f} of 100 (median {money(np.median(g[trade_mask]))}); "
              f"vs the 10 other no-degree careers: {wins(r, ~trade_mask):.0f} (median {money(np.median(g[~trade_mask]))})")
        print("by degree career (all who enrol / those who land it):")
        for i, c in enumerate(DEGREE):
            mk = r["cd"] == i
            print(f"  {c[0]:30s} {wins(r, mk):5.0f} {wins(r, mk & r['landed']):5.0f}   median {money(np.median(g[mk]))}")
        print("by no-degree career (share of runs where the DEGREE life wins against it):")
        for i, c in enumerate(NODEG):
            mk = r["cn"] == i
            print(f"  {c[0]:30s} {wins(r, mk):5.0f}   landed-only {wins(r, mk & r['landed']):5.0f}")
        print("head-to-head grid (no luck): degree careers beaten by each no-degree career")
        for j, c in enumerate(NODEG):
            print(f"  {c[0]:30s} beats {int((~w[:, j]).sum()):2d} of 25 degrees   lifetime {money(ln[j])}")
        for i, c in enumerate(DEGREE):
            print(f"  {c[0]:30s} beats {int(w[i].sum()):2d} of 25 no-degree careers   lifetime {money(ld[i])}")
        d_l = (r["cum_a"] - r["cum_b"])[r["landed"]]
        med = np.median(d_l, axis=0)
        print(f"landed-only median gap is deepest at birthday {AGES[np.argmin(med)] + 1}: {money(med.min())}; "
              f"crosses zero at birthday {AGES[np.argmax(med > 0)] + 1}")
        print(f"everyone who finishes ({100*r['finish'].mean():.0f} of 100): ahead in {wins(r, r['finish']):.0f}, "
              f"median {money(np.median(g[r['finish']]))}")
        print(f"mean gap {money(g.mean())}; no-degree life: share who quit the apprenticeship {100*r['quit_trade'].mean():.0f} of 100")
        tests = [("vs the average high-school job", dict(average_hs=True)),
                 ("average net price $86,640", dict(cost=86_640)),
                 ("dropouts earn 10% more (BLS some-college gap)", dict(dropout_bonus=0.10)),
                 ("tuition only $49,160", dict(cost=49_160)), ("free degree", dict(cost=0.0)),
                 ("degree costs $240K", dict(cost=240_000)),
                 ("loan at 6.52%", dict(apr=0.0652)), ("loan at 11.4%", dict(apr=0.114)), ("loan at 14%", dict(apr=0.14)),
                 ("20-year loan", dict(term=20)),
                 ("30% need a fifth year", dict(fifth_year=0.30)),
                 ("finish odds 80%", dict(p_finish=0.80)), ("finish odds 55%", dict(p_finish=0.55)),
                 ("everyone finishes", dict(p_finish=1.0)),
                 ("everyone lands a degree job", dict(under_scale=0.0)),
                 ("everyone finishes and lands", dict(p_finish=1.0, under_scale=0.0)),
                 ("every apprentice finishes", dict(trade_quit=0.0)), ("apprentice quit rate 60%", dict(trade_quit=0.60)),
                 ("trades stop at 60", dict(trade_stop=60)), ("trades stop at 55", dict(trade_stop=55)),
                 ("trade pay +15%", dict(trade_pay=1.15)), ("trade pay +30%", dict(trade_pay=1.30)),
                 ("trade pay -15%", dict(trade_pay=0.85)),
                 ("money grows 3% a year", dict(discount=0.03)), ("money grows 5% a year", dict(discount=0.05)),
                 ("money grows 7% a year", dict(discount=0.07)),
                 ("AI severe + trade pay +15%", dict(ai="severe", trade_pay=1.15)),
                 ("AI severe, loan at 11.4%", dict(ai="severe", apr=0.114))]
        for label, kw in tests:
            s = simulate(**kw)
            print(f"  {label:32s} degree ahead in {wins(s):5.1f} of 100, median gap {money(np.median(s['gap']))}, "
                  f"landed-only {wins(s, s['landed']):.0f}")
        for name in ("moderate", "severe", "extreme"):
            s = simulate(ai=name)
            print(f"  AI {name:9s} landed share {100*s['landed'].mean():.0f}; landed-only win {wins(s, s['landed']):.0f}; "
                  f"high-exposure degrees {wins(s, np.array([c[2]=='H' for c in DEGREE])[s['cd']]):.0f}; "
                  f"low-exposure degrees {wins(s, np.array([c[2]=='L' for c in DEGREE])[s['cd']]):.0f}")
        b0 = np.array([c[2] == 'H' for c in DEGREE])[r['cd']]
        print(f"  base: high-exposure degrees {wins(r, b0):.0f}; low-exposure {wins(r, np.array([c[2]=='L' for c in DEGREE])[r['cd']]):.0f}")
        for sd in (1, 2, 3):
            s = simulate(seed=sd)
            print(f"  seed {sd}: ahead in {wins(s):.1f}, median {money(np.median(s['gap']))}")
