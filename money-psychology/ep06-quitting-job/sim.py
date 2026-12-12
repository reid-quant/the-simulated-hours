"""
The Simulated Hours - The Real Math of Quitting Your Job to Start a Business
20,000 simulated founders over five years (60 months). Each founder gets ONE
business idea and plays it two ways in two parallel lives:
  path 1  cold turkey   - quits the day job on day one, lives off savings
  path 2  side-builder  - keeps the day job, builds at 60% speed, goes
                          full-time once the business covers core bills
                          (3-month average). At month 18, if the business
                          is still not bringing in real money (3-month
                          average under 1,000 a month), it is killed
Plain numpy, fixed seed. Monthly steps. Today's dollars.
MODEL - NOT A FORECAST - NOT FINANCIAL ADVICE

All parameters below were set once, before the first run, and were not
adjusted to hit any number in the script. They are round, plausible guesses:
- savings 35,000; core living bills 3,000 a month; business running costs
  400 a month; day-job take-home 4,200 a month (side-builder banks the rest).
- business idea: mature monthly revenue P is lognormal (median 3,000,
  sigma 1.1), so roughly half of ideas can ever cover the bills.
  ramp time T (full-time months to reach ~63% of P) is lognormal (median 15
  months, sigma 0.5). revenue(t) = P * (1 - exp(-effort_months / T)) with
  month-to-month noise (lognormal sigma 0.25).
- "broke" = cash below zero. A broke founder stops and goes back to work.
"""
import numpy as np

SEED, N, MONTHS = 2026, 20_000, 60
rng = np.random.default_rng(SEED)

SAVINGS = 35_000
BILLS = 3_000
BIZ_COST = 400
TAKE_HOME = 4_200
SIDE_SPEED = 0.6
KILL_MONTH = 18
KILL_REVENUE = 1_000  # "real money" bar at the kill switch (a third of bills)

P = rng.lognormal(np.log(3_000), 1.1, N)
T = rng.lognormal(np.log(15), 0.5, N)
noise = rng.lognormal(-0.25**2 / 2, 0.25, (N, MONTHS))  # same luck in both lives


def revenue(effort, i_month):
    return P * (1 - np.exp(-effort / T)) * noise[:, i_month]


def cold_turkey():
    cash = np.full(N, float(SAVINGS))
    alive = np.ones(N, bool)
    broke_month = np.full(N, -1)
    effort = np.zeros(N)
    for m in range(MONTHS):
        effort = effort + alive
        r = revenue(effort, m)
        cash = np.where(alive, cash + r - BILLS - BIZ_COST, cash)
        newly = alive & (cash < 0)
        broke_month[newly] = m + 1
        alive &= ~newly
    # a broke founder returns to a job: bank (take-home - bills) for the rest
    back = ~alive
    months_back = np.where(back, MONTHS - broke_month, 0)
    cash_end = np.where(back, cash + months_back * (TAKE_HOME - BILLS), cash)
    return dict(alive=alive, broke_month=broke_month, cash_at_stop=cash, cash_end=cash_end,
                rev_end=np.where(alive, r, 0))


def side_builder(speed=SIDE_SPEED, kill=KILL_MONTH, quit_frac=1.0, kill_rev=KILL_REVENUE):
    cash = np.full(N, float(SAVINGS))
    state = np.zeros(N, int)  # 0 side, 1 full-time, 2 killed, 3 broke after quitting
    effort = np.zeros(N)
    hist = np.zeros((N, 3))
    quit_month = np.full(N, -1)
    kill_cash = np.full(N, np.nan)
    for m in range(MONTHS):
        building = (state == 0) | (state == 1)
        effort = effort + np.where(state == 0, speed, 0) + np.where(state == 1, 1.0, 0)
        r = np.where(building, revenue(effort, m), 0)
        side = state == 0
        full = state == 1
        cash = cash + np.where(side, TAKE_HOME - BILLS - BIZ_COST + r, 0)
        cash = cash + np.where(full, r - BILLS - BIZ_COST, 0)
        cash = cash + np.where(state >= 2, TAKE_HOME - BILLS, 0)
        newly_broke = full & (cash < 0)
        state[newly_broke] = 3
        hist = np.roll(hist, -1, axis=1); hist[:, -1] = r
        avg3 = hist.mean(axis=1) if m >= 2 else np.zeros(N)
        go = side & (avg3 >= quit_frac * BILLS)
        state[go] = 1; quit_month[go] = m + 1
        if m + 1 == kill:
            k = (state == 0) & (avg3 < kill_rev)
            state[k] = 2; kill_cash[k] = cash[k]
    return dict(state=state, quit_month=quit_month, cash_end=cash, kill_cash=kill_cash)


def pct(x):
    return round(100 * float(np.mean(x)), 1)


ct = cold_turkey()
sb = side_builder()
ever_quit = sb["quit_month"] > 0
print("=== cold turkey ===")
print("survived 5 years (never broke):", pct(ct["alive"]), "%")
print("went broke within 5 years:", pct(~ct["alive"]), "%")
print("median month of going broke (of those who did):", np.median(ct["broke_month"][~ct["alive"]]))
print("median cash at month 60, all runs (broke ones back at work after):", round(np.median(ct["cash_end"]), -3))
print("median cash at month 60, survivors only:", round(np.median(ct["cash_end"][ct["alive"]]), -3))
print("=== side-builder ===")
print("made it full-time (ever quit for the business):", pct(ever_quit), "%")
print("full-time and still running at month 60:", pct(sb["state"] == 1), "%")
print("went broke after quitting:", pct(sb["state"] == 3), "%")
print("hit the month-18 kill switch:", pct(sb["state"] == 2), "%")
print("still side-building at month 60 (never quit, never killed):", pct(sb["state"] == 0), "%")
print("never broke at any point:", pct(sb["state"] != 3), "%")
print("median month of quitting (those who quit):", np.median(sb["quit_month"][ever_quit]))
print("median cash at month 60, all runs:", round(np.median(sb["cash_end"]), -3))
print("median cash at month 60, full-time runs:", round(np.median(sb["cash_end"][sb["state"] == 1]), -3))
kc = sb["kill_cash"][sb["state"] == 2]
print("kill-switch: median cash at month 18:", round(np.median(kc), -3),
      " gain vs 35k start:", round(np.median(kc) - SAVINGS, -3), " min:", round(kc.min(), -3))
print("=== comparison ===")
print("odds ratio, side full-time / cold-turkey survived:", round(np.mean(ever_quit) / np.mean(ct["alive"]), 2))
print("same idea, cold turkey broke but side-builder made it full-time:", pct(~ct["alive"] & ever_quit), "%")
print("=== sensitivity (side-builder full-time % / cold-turkey survival %) ===")
for spd in (0.4, 0.5, 0.6, 0.8):
    s = side_builder(speed=spd)
    print(f"side speed {spd:.1f}: full-time {pct(s['quit_month'] > 0)} %  kill {pct(s['state'] == 2)} %  broke {pct(s['state'] == 3)} %")
for kr in (500, 1500, 3000):
    s = side_builder(kill_rev=kr)
    print(f"kill bar {kr}/month: full-time {pct(s['quit_month'] > 0)} %  kill {pct(s['state'] == 2)} %  median cash {round(np.median(s['cash_end']), -3)}")
for k in (12, 24):
    s = side_builder(kill=k)
    print(f"kill at month {k}: full-time {pct(s['quit_month'] > 0)} %  kill {pct(s['state'] == 2)} %")
