"""
The Simulated Hours
The AI Spending Trap: what happens if the math doesn't pay back?
Run 21 Nov 2026.

Not a forecast. Not financial advice. Change the numbers and re-run.

A payback stress test, not a price forecast. 20,000 simulated futures for one
question: does AI revenue ever cover the yearly cost of the kit being bought?

Yearly cost of the kit = wear-and-tear on everything bought so far
(chips die fast, buildings die slow) + running costs + a 10% return.
"Pays back" in a year = AI revenue that year >= yearly cost of the kit.

Inputs (sources in the episode notes; ranges are my assumptions):
  CAPEX        big-four capital spending, $B. 2026 = company guidance midpoint.
  AI_SHARE     share of that spending that is AI kit            (assumption)
  CHIP_SHARE   share of AI kit that is chips/servers/networking (~425 of 730)
  chip life    years before a chip is worth nothing: books say 5-6, skeptics 3
  revenue      2026 AI revenue and how fast it grows            (assumption)
"""
import numpy as np

SEED = 21          # fixed, so you get the same numbers as the video
N = 20_000
YEARS = np.arange(2024, 2032)                  # cohorts and test years
CAPEX_KNOWN = {2024: 250.0, 2025: 410.0, 2026: 730.0}
CHIP_SHARE, BUILDING_LIFE, HURDLE = 0.58, 20.0, 0.10
US_HOUSEHOLDS = 134e6
SAM_FUND, TOP7_WEIGHT = 100_000, 0.332         # S&P 500 weight, 21 Nov 2026


def simulate(n=N, seed=SEED, chip_life=None, growth_med=0.60, capex_flat=False):
    rng = np.random.default_rng(seed)
    ai_share = rng.uniform(0.65, 0.85, n)
    life = (rng.triangular(2.5, 4.5, 6.0, n) if chip_life is None
            else np.full(n, float(chip_life)))
    opex = rng.uniform(0.30, 0.60, n)          # power, staff, cooling vs wear

    # --- spending path ($B per year) ---
    capex = np.zeros((n, len(YEARS)))
    for y, v in CAPEX_KNOWN.items():
        capex[:, y - 2024] = v
    g27 = 0.0 if capex_flat else rng.uniform(0.20, 0.65, n)
    g28 = 0.0 if capex_flat else rng.uniform(0.00, 0.25, n)
    capex[:, 3] = capex[:, 2] * (1 + g27)
    capex[:, 4] = capex[:, 3] * (1 + g28)
    for j in range(5, len(YEARS)):
        capex[:, j] = capex[:, 4]              # then flat
    ai_capex = capex * ai_share[:, None]

    # --- yearly cost of the kit ---
    cost = np.zeros_like(capex)
    for t in range(len(YEARS)):
        for c in range(t + 1):                 # cohort c still on the books?
            age = t - c
            chips_alive = np.clip(life - age, 0, 1)   # last partial year
            cost[:, t] += ai_capex[:, c] * (CHIP_SHARE / life * chips_alive
                                            + (1 - CHIP_SHARE) / BUILDING_LIFE)
    cost *= (1 + opex[:, None]) * (1 + HURDLE)

    # --- AI revenue path ---
    rev = np.zeros_like(capex)
    rev[:, 2] = rng.uniform(120, 220, n)       # 2026
    g = np.exp(rng.normal(np.log(growth_med), 0.35, n))
    fade = rng.uniform(0.55, 0.85, n)          # growth cools every year
    for j in range(3, len(YEARS)):
        rev[:, j] = rev[:, j - 1] * (1 + g * np.exp(rng.normal(0, 0.15, n)))
        g = g * fade
    return rev, cost


def odds_by(rev, cost, year):
    j = year - 2024
    return 100 * np.mean((rev[:, 2:j + 1] >= cost[:, 2:j + 1]).any(axis=1))


if __name__ == "__main__":
    rev, cost = simulate()
    gap28 = np.median(cost[:, 4] - rev[:, 4])

    print("HERO NUMBERS (20,000 runs)")
    print(f"1. AI pays its own way by 2030:  {odds_by(rev, cost, 2030):.0f} in 100")
    print(f"2. Median 2028 shortfall:        ${gap28:,.0f}B a year "
          f"= ${gap28*1e9/US_HOUSEHOLDS/12:,.0f} a month per US household")
    print(f"3. Sam's $100K index fund:       ${SAM_FUND*TOP7_WEIGHT:,.0f} sits in 7 companies")
    six, three = (odds_by(*simulate(chip_life=L), 2030) for L in (6, 3))
    print(f"4. Chip-life dial (6 yrs -> 3):  {six:.0f} in 100 -> {three:.0f} in 100")
    flat = odds_by(*simulate(capex_flat=True), 2030)
    print(f"5. Twist | budget stops growing: {flat:.0f} in 100")
    fast = odds_by(*simulate(growth_med=1.20), 2030)
    slow = odds_by(*simulate(growth_med=0.30), 2030)
    print(f"   Stress | sales growth doubled / halved: {fast:.0f} / {slow:.0f} in 100")

    print()
    print("SUPPORTING FIGURES (middle run)")
    print(f"   2026: AI sales ${np.median(rev[:, 2]):,.0f}B vs yearly bill ${np.median(cost[:, 2]):,.0f}B")
    print(f"   2028: AI sales ${np.median(rev[:, 4]):,.0f}B vs yearly bill ${np.median(cost[:, 4]):,.0f}B")
    print(f"   2026 spending per US household: ${CAPEX_KNOWN[2026]*1e9/US_HOUSEHOLDS:,.0f}")
