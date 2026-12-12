"""
The Simulated Hours - The Exact Salary Where Money Stops Making You Happier
20,000 simulated 30-year careers. Every career is lived twice, with the same
pay, markets and bad luck: once by an "upgrader" (each raise becomes lifestyle,
and their circle of friends moves up with them) and once by an "anchor"
(keeps half of each raise and builds a cushion). Plain numpy, fixed seed.
All money is in today's dollars (inflation removed).

Happiness here is a 0-100 "how did today feel" score with four parts:
  1. money you spend   : +A points per doubling of spending (log income, Killingsworth 2021)
  2. adaptation        : you get used to a new level; a share THETA of the gain fades
                         as your habit level catches up (Brickman et al. 1978)
  3. comparison        : -C points per doubling of what your circle spends (Luttmer 2005)
  4. money worry       : up to -W points when your cushion is below 6 months of spending
The weights are model choices, not measured constants (see README.md).
MODEL - NOT A FORECAST - NOT FINANCIAL ADVICE
"""
import numpy as np

SEED, N, YEARS = 2026, 20_000, 30
rng = np.random.default_rng(SEED)

# ---- happiness weights (model choices) ----
A, THETA, HABIT_SPEED = 4.0, 0.5, 0.4    # points per doubling; half of it fades; habit closes 40% of gap a year
C = 1.5                                  # comparison penalty per doubling of your circle's spending
W, CUSHION_MONTHS = 8.0, 6               # worry penalty at an empty cushion; 6 months = no worry
BASE = 60.0                              # score of a $50k-spending person with no worry, peers at $50k

# ---- shared world ----
NEEDS = 30_000                           # rent, food, transport floor that can't be cut
START_MED, START_SD = 55_000, 0.5        # starting pay spread (lognormal) so careers span ~$25k-$500k
REAL_RETURN_MEAN, REAL_RETURN_SD = 0.05, 0.16
JOB_LOSS_PROB, JOB_LOSS_CUT = 0.04, 0.25
RAISE_MEAN, RAISE_SD = 0.015, 0.03
PROMO_PROB, PROMO_SIZE = 0.08, 0.12
DEBT_RATE = 0.12
PEER_DRIFT = 0.01                        # an anchored circle's spending still grows 1% a year

start = START_MED * np.exp(rng.normal(0, START_SD, N))
market = rng.normal(REAL_RETURN_MEAN, REAL_RETURN_SD, (N, YEARS))
raise_shock = rng.normal(RAISE_MEAN, RAISE_SD, (N, YEARS))
promo = rng.random((N, YEARS)) < PROMO_PROB
job_loss = rng.random((N, YEARS)) < JOB_LOSS_PROB

def log2(x):
    return np.log2(np.maximum(x, 1.0))

def career(save_share, creep, peers_follow):
    """save_share: share of pay above NEEDS saved at the start.
    creep: share of every raise that becomes lifestyle.
    peers_follow: True = your circle moves up to match your spending."""
    income = start.copy()
    life = (1 - save_share) * np.maximum(income - NEEDS, 0)
    spend = NEEDS + life
    habit = spend.copy()
    peers = spend.copy()
    cushion = np.zeros(N)
    H = np.zeros((N, YEARS)); INC = np.zeros((N, YEARS)); WORRY = np.zeros((N, YEARS))
    for t in range(YEARS):
        pay = np.where(job_loss[:, t], 0.0, income)
        this_spend = np.where(job_loss[:, t], spend * (1 - JOB_LOSS_CUT), spend)
        cushion += pay - this_spend
        r = np.where(cushion >= 0, market[:, t], DEBT_RATE)
        cushion *= 1 + r
        months = 12 * cushion / spend
        worry = W * np.clip(1 - months / CUSHION_MONTHS, 0, 1.5)   # debt hurts a bit more than zero
        habit += HABIT_SPEED * (this_spend - habit)
        peers = spend.copy() if peers_follow else peers * (1 + PEER_DRIFT)
        H[:, t] = (BASE + A * (log2(this_spend) - THETA * log2(habit) - (1 - THETA) * log2(50_000))
                   - C * (log2(peers) - log2(50_000)) - worry)
        INC[:, t] = income; WORRY[:, t] = worry
        growth = raise_shock[:, t] + np.where(promo[:, t], PROMO_SIZE, 0.0)
        new_income = income * (1 + growth)
        raise_amt = new_income - income
        # a raise: creep share becomes lifestyle; a pay cut comes out of lifestyle in full
        spend = np.maximum(NEEDS, spend + np.where(raise_amt > 0, creep * raise_amt, raise_amt))
        income = new_income
    return H, INC, WORRY

UP = career(save_share=0.15, creep=0.90, peers_follow=True)    # the upgrader
AN = career(save_share=0.15, creep=0.50, peers_follow=False)   # the anchor

# ---- happiness by salary: pool years 10-30 so every career has settled ----
edges = np.array([0, 30, 40, 50, 60, 75, 90, 100, 120, 150, 200, 250, 300, 400, 1e9]) * 1000
def curve(res):
    H, INC, WORRY = res
    h, inc, w = H[:, 9:].ravel(), INC[:, 9:].ravel(), WORRY[:, 9:].ravel()
    b = np.digitize(inc, edges) - 1
    out = []
    for k in range(len(edges) - 1):
        m = b == k
        if m.sum() > 500:
            out.append((edges[k], edges[k + 1], np.median(inc[m]), h[m].mean(), w[m].mean(), m.sum()))
    return out

for name, res in (("UPGRADER", UP), ("ANCHOR", AN)):
    print(f"\n{name}: pay band -> mean score, mean worry penalty, person-years")
    for lo, hi, med, h, w, n in curve(res):
        print(f"  ${lo/1e3:>4.0f}k-{min(hi,1e6)/1e3:>4.0f}k  med ${med/1e3:6.1f}k  score {h:5.1f}  worry {w:4.1f}  n={n}")

def flat_point(res, per_10k=0.1):
    """first pay level where one more $10k adds under `per_10k` points (fit between band medians)"""
    c = curve(res)
    for (_, _, m0, h0, _, _), (_, _, m1, h1, _, _) in zip(c, c[1:]):
        if (h1 - h0) / ((m1 - m0) / 10_000) < per_10k:
            return m0
    return np.nan

print("\npay where +$10k adds < 0.1 pts   UPGRADER:", round(flat_point(UP), -3), "  ANCHOR:", round(flat_point(AN), -3))
print("pay where +$10k adds < 0.25 pts  UPGRADER:", round(flat_point(UP, .25), -3), "  ANCHOR:", round(flat_point(AN, .25), -3))

# who ends a career happier, same luck
print("\nyear-30 score median  UPGRADER:", round(np.median(UP[0][:, -1]), 1), " ANCHOR:", round(np.median(AN[0][:, -1]), 1))
print("anchor happier in year 30:", round((AN[0][:, -1] > UP[0][:, -1]).mean() * 100, 1), "% of careers")
print("share of years 10-30 with real money worry (penalty > 2)  UPGRADER:",
      round((UP[2][:, 9:] > 2).mean() * 100, 1), "%  ANCHOR:", round((AN[2][:, 9:] > 2).mean() * 100, 1), "%")
hi = UP[1][:, 9:] > 150_000
print("  ...among years earning over $150k  UPGRADER:", round((UP[2][:, 9:][hi] > 2).mean() * 100, 1),
      "%  ANCHOR:", round((AN[2][:, 9:][hi] > 2).mean() * 100, 1), "%")
# upgrader needs how much more pay to match the anchor's score?
cu, ca = curve(UP), curve(AN)
for target_pay in (60_000, 100_000):
    ha = np.interp(target_pay, [c[2] for c in ca], [c[3] for c in ca])
    need = np.interp(ha, [c[3] for c in cu], [c[2] for c in cu])
    print(f"anchor at ${target_pay/1e3:.0f}k scores {ha:.1f}; upgrader needs ~${need/1e3:.0f}k to match")

# whole-career view: average daily score over all 30 years, same luck
up_avg, an_avg = UP[0].mean(1), AN[0].mean(1)
print("\n30-year average score  UPGRADER:", round(np.median(up_avg), 1), " ANCHOR:", round(np.median(an_avg), 1))
print("anchor happier on average over the career:", round((an_avg > up_avg).mean() * 100, 1), "% of careers")
yrs = (AN[0] > UP[0]).mean(0) * 100
print("share of careers where anchor is happier, years 1/5/10/20/30:", [round(yrs[i], 1) for i in (0, 4, 9, 19, 29)])
print("worried years (penalty > 2) per career, median  UPGRADER:", np.median((UP[2] > 2).sum(1)), " ANCHOR:", np.median((AN[2] > 2).sum(1)))
print("upgrader happier in years 10-30 (pooled):", round((UP[0][:, 9:] > AN[0][:, 9:]).mean() * 100, 1), "% of person-years")
