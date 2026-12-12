"""
The Simulated Hours - Why Your Brain Is Wired to Lose at Trading and Crypto
20,000 simulated retail investors over 10 years (120 months). Every one starts
with $25,000 and adds $400 a month ($73,000 of their own money in total).
Each person lives three lanes on the SAME market path:
  1. Index: buys the whole market, low fee, never touches it.
  2. Active: chases high-volatility bets (meme coins, options, hot stocks).
  3. 90/10 firewall: 90% of every dollar to the index, 10% to a "fun money"
     account that is never topped up again once it blows up.
Plain numpy, fixed seed. Nominal dollars. MODEL - NOT A FORECAST - NOT ADVICE.

Assumptions (set before looking at results; sources in packaging-and-research.md):
- Market: 9% a year expected (arithmetic), 16% volatility, monthly normal
  log returns. Roughly the long-run US stock market, nominal.
- Index fee: 0.05% a year.
- Active trader: market exposure x1.5 plus a large stock-specific swing
  (70% a year, fat-tailed Student-t, df=3), and a drag of 6.5 points a year
  versus the market from fees, spreads and bad timing (Barber & Odean 2000,
  the households that traded most). Contributions keep going in.
- Fun account "blows up" when it is worth less than 25% of the money put in;
  after that its 10% share goes to the index instead.
"""
import numpy as np

SEED, N, MONTHS = 2026, 20_000, 120
rng = np.random.default_rng(SEED)

START, MONTHLY = 25_000, 400
PUT_IN = START + MONTHLY * MONTHS                       # 73,000

MKT_MU, MKT_SD = 0.09, 0.16
INDEX_FEE = 0.0005
BETA, IDIO_SD, T_DF = 1.5, 0.70, 3
ACTIVE_DRAG = 0.065
BLOWUP = 0.25

# monthly market log returns, matched to a 9% arithmetic annual mean
m_sd = MKT_SD / np.sqrt(12)
m_mu = np.log(1 + MKT_MU) / 12 - m_sd**2 / 2         # so E[annual growth] = 9%
mkt_log = rng.normal(m_mu, m_sd, (N, MONTHS))
mkt = np.exp(mkt_log) - 1                                 # simple monthly return

# active: beta x market + fat-tailed idiosyncratic swing, minus drag.
t = rng.standard_t(T_DF, (N, MONTHS)) / np.sqrt(T_DF / (T_DF - 2))   # unit variance
idio_sd = IDIO_SD / np.sqrt(12)
idio_log = idio_sd * t - idio_sd**2 / 2                   # mean-zero in simple terms (approx.)
act_log = np.log1p(BETA * mkt) + idio_log - ACTIVE_DRAG / 12
act = np.exp(act_log) - 1
act = np.maximum(act, -0.99)

idx = mkt - INDEX_FEE / 12

def run(r, start, monthly):
    w = np.full(N, float(start))
    for m in range(MONTHS):
        w = w * (1 + r[:, m]) + monthly
    return w

index_w = run(idx, START, MONTHLY)
active_w = run(act, START, MONTHLY)

# 90/10 firewall
core = np.full(N, 0.9 * START); fun = np.full(N, 0.1 * START)
fun_in = np.full(N, 0.1 * START); alive = np.ones(N, bool)
for m in range(MONTHS):
    core = core * (1 + idx[:, m]); fun = fun * (1 + act[:, m])
    dead = alive & (fun < BLOWUP * fun_in)
    alive &= ~dead
    core += 0.9 * MONTHLY + np.where(alive, 0, 0.1 * MONTHLY)
    fun += np.where(alive, 0.1 * MONTHLY, 0); fun_in += np.where(alive, 0.1 * MONTHLY, 0)
firewall_w = core + fun

# two other readings of the firewall rule, for comparison
fw_always = 0.9 * index_w + 0.1 * active_w          # 10% always flows to fun money, never redirected
core2 = np.full(N, 0.9 * START); fun2 = np.full(N, 0.1 * START); fin2 = fun2.copy(); alive2 = np.ones(N, bool); cash = np.zeros(N)
for m in range(MONTHS):
    core2 = core2 * (1 + idx[:, m]) + 0.9 * MONTHLY; fun2 = fun2 * (1 + act[:, m])
    alive2 &= ~(fun2 < BLOWUP * fin2)
    fun2 += np.where(alive2, 0.1 * MONTHLY, 0); fin2 += np.where(alive2, 0.1 * MONTHLY, 0)
    cash += np.where(alive2, 0, 0.1 * MONTHLY)        # after a blow-up the 10% sits in cash
fw_cash = core2 + fun2 + cash

med = lambda x: float(np.median(x))
r1k = lambda x: round(x / 1000) * 1000
print(f"money put in: {PUT_IN:,}")
print(f"median final  index: {r1k(med(index_w)):,.0f}  active: {r1k(med(active_w)):,.0f}  90/10: {r1k(med(firewall_w)):,.0f}")
print(f"active traders who ended below money put in: {100*np.mean(active_w < PUT_IN):.1f} %")
print(f"active traders who beat their own index lane: {100*np.mean(active_w > index_w):.1f} %")
print(f"active traders who at least doubled their index lane: {100*np.mean(active_w >= 2*index_w):.1f} %")
print(f"index investors who ended below money put in: {100*np.mean(index_w < PUT_IN):.1f} %")
print(f"90/10 vs index median ratio: {med(firewall_w)/med(index_w):.3f}")
print(f"90/10 median / active median: {med(firewall_w)/med(active_w):.1f}x")
print(f"90/10 other readings: 10% always to fun money: {r1k(med(fw_always)):,.0f}   blown-up 10% kept in cash: {r1k(med(fw_cash)):,.0f}")
print(f"fun accounts that blew up: {100*(1-alive.mean()):.1f} %")
print(f"p10/p50/p90 active: {np.percentile(active_w,[10,50,90]).round(-3)}")
print(f"p10/p50/p90 index : {np.percentile(index_w,[10,50,90]).round(-3)}")


# Sensitivity grid (python sim.py v): same market and same stock-specific draws,
# only the two guessed active-trader dials change. The index lane does not move.
import sys
if len(sys.argv) > 1 and sys.argv[1] == "v":
    print("SENSITIVITY (active-trader drag and stock-specific volatility; index lane unchanged)")
    print("  columns: index median | active median | 90/10 median | % active below money put in | % active beat index | % active doubled index | 90/10 / index | 90/10 / active")
    for drag in (0.065, 0.10, 0.15):
        for vol in (0.5, 0.7, 0.9):
            sd = vol / np.sqrt(12)
            a = np.maximum(np.exp(np.log1p(BETA * mkt) + sd * t - sd**2 / 2 - drag / 12) - 1, -0.99)
            aw = run(a, START, MONTHLY)
            c = np.full(N, 0.9 * START); f = np.full(N, 0.1 * START); fi = f.copy(); al = np.ones(N, bool)
            for m in range(MONTHS):
                c = c * (1 + idx[:, m]); f = f * (1 + a[:, m])
                al &= ~(al & (f < BLOWUP * fi))
                c += 0.9 * MONTHLY + np.where(al, 0, 0.1 * MONTHLY)
                f += np.where(al, 0.1 * MONTHLY, 0); fi += np.where(al, 0.1 * MONTHLY, 0)
            fw = c + f
            print(f"  drag {drag:.3f} vol {vol}: {r1k(med(index_w)):,.0f}  active: {r1k(med(aw)):,.0f}  90/10: {r1k(med(fw)):,.0f} | "
                  f"{100*np.mean(aw < PUT_IN):.1f} % | {100*np.mean(aw > index_w):.1f} % | {100*np.mean(aw >= 2*index_w):.1f} % | "
                  f"{med(fw)/med(index_w):.3f} | {med(fw)/med(aw):.1f}x")
