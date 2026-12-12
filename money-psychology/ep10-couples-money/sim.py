"""
The Simulated Hours - The Money Habit That Breaks Most Couples
20,000 simulated 20-year marriages: a natural saver married to a natural
spender, combined pay $130,000 a year, same markets, same surprise bills.
Two money systems, nothing else changes:
  A) uncoordinated separate accounts: bills split loosely, each person saves
     whatever is left over (household savings ~8% of pay on average, noisy),
     no shared emergency fund, surprise bills land on whoever is hit.
  B) "yours, mine and ours": pay lands in a joint account, bills and 18%
     automated savings come out first (a shared cash cushion is filled first,
     the rest is invested), then equal fixed fun money for each partner.
Plain numpy, fixed seed. All money in today's dollars (inflation removed).
MODEL - NOT A FORECAST - NOT FINANCIAL ADVICE

Assumptions (guesses, not measured from data, unless noted):
- Pay $130k combined, real pay growth 1%/yr with noise.
- Stocks: real return mean 5%, sd 16% a year (long-run US equity, after
  inflation, rounded down). Cash cushion earns 0% real.
- Surprise bills: on average 0.5 a year (one every two years) (Poisson), each $5k-$15k uniform.
- Uncoordinated savings: saver saves ~6% of household pay, spender ~2%,
  each year +/- noise (sd 2 pts each), floored at 0. Saver keeps up to $8k
  of that as cash; the rest is invested. Spender keeps no cash.
- Who gets hit by a surprise bill in A: 50/50. If the saver is hit, the
  saver's cash pays first; anything left goes on a credit card.
- Card debt: 22% APR. In A, card debt is paid off from that year's savings
  before anything is invested. In B, a bill the cushion cannot cover also
  goes on the card and is paid from the next savings.
- B cushion target: $20k.
- "High-stress money year" (the number used in the video): a year the couple
  ends with more than $5k of credit-card debt. A looser count (any surprise
  bill on a card, or any card debt at year end) is printed too.
"""
import numpy as np

SEED, N, YEARS = 2026, 20_000, 20
rng = np.random.default_rng(SEED)

PAY0 = 130_000
PAY_GROWTH, PAY_SD = 0.01, 0.02
R_MEAN, R_SD = 0.05, 0.16
SHOCK_RATE, SHOCK_LO, SHOCK_HI = 0.5, 5_000, 15_000
CARD_APR = 0.22
STRESS_DEBT = 5_000   # "major" stress: ending a year with more than $5k of card debt

SAVER_RATE, SPENDER_RATE, RATE_SD = 0.06, 0.02, 0.02
SAVER_CASH_CAP = 8_000
OURS_RATE, CUSHION = 0.18, 20_000

INFL = 0.025   # only used for the future-dollars view

def build_world(shock_rate=SHOCK_RATE, nominal=False, seed=SEED):
    """Same random draws for both systems. nominal=True adds 2.5% inflation
    to pay growth, returns and bill sizes (future dollars)."""
    global pay, ret, shock_amt, saver_hit_amt, saver_rate, spender_rate
    rng = np.random.default_rng(seed)
    g = PAY_GROWTH + (INFL if nominal else 0)
    pay = PAY0 * np.cumprod(1 + rng.normal(g, PAY_SD, (N, YEARS)), axis=1) / (1 + g)
    ret = rng.normal(R_MEAN, R_SD, (N, YEARS))
    if nominal:
        ret = (1 + ret) * (1 + INFL) - 1
    price = (1 + INFL) ** np.arange(YEARS) if nominal else np.ones(YEARS)
    n_shocks = rng.poisson(shock_rate, (N, YEARS))
    shock_amt = np.zeros((N, YEARS)); saver_hit_amt = np.zeros((N, YEARS))
    for k in range(n_shocks.max()):
        has = n_shocks > k
        amt = rng.uniform(SHOCK_LO, SHOCK_HI, (N, YEARS)) * has * price
        who = rng.random((N, YEARS)) < 0.5
        shock_amt += amt; saver_hit_amt += amt * who
    saver_rate = np.clip(rng.normal(SAVER_RATE, RATE_SD, (N, YEARS)), 0, None)
    spender_rate = np.clip(rng.normal(SPENDER_RATE, RATE_SD, (N, YEARS)), 0, None)

build_world()

def run(system, ours_rate=OURS_RATE, cushion=CUSHION, unco_scale=1.0):
    invest = np.zeros(N); cash = np.zeros(N); card = np.zeros(N)
    stress = np.zeros(N, int); big_stress = np.zeros(N, int)
    saved_share = np.zeros(N)
    path = np.zeros((N, YEARS))
    for t in range(YEARS):
        p = pay[:, t]
        card *= 1 + CARD_APR
        if system == "A":
            s_save = saver_rate[:, t] * unco_scale * p
            sp_save = spender_rate[:, t] * unco_scale * p
            saved_share += (s_save + sp_save) / p / YEARS
            # saver's cash pays the saver's surprise bills; the rest goes on a card
            from_cash = np.minimum(cash, saver_hit_amt[:, t])
            cash -= from_cash
            on_card = shock_amt[:, t] - from_cash
            card += on_card
            budget = s_save + sp_save
            pay_card = np.minimum(card, budget); card -= pay_card; budget -= pay_card
            # saver tops up cash first (only out of the saver's part), rest invested
            top = np.minimum(np.maximum(SAVER_CASH_CAP - cash, 0), np.minimum(budget, s_save))
            cash += top; budget -= top
        else:
            budget = ours_rate * p
            saved_share += ours_rate / YEARS
            from_cash = np.minimum(cash, shock_amt[:, t])
            cash -= from_cash
            on_card = shock_amt[:, t] - from_cash
            card += on_card
            pay_card = np.minimum(card, budget); card -= pay_card; budget -= pay_card
            top = np.minimum(np.maximum(cushion - cash, 0), budget)
            cash += top; budget -= top
        invest = invest * (1 + ret[:, t]) + budget
        stress += ((on_card > 0) | (card > 0)).astype(int)
        big_stress += (card > STRESS_DEBT).astype(int)
        path[:, t] = invest + cash - card
    return invest + cash - card, stress, saved_share, big_stress, path


def med(x):
    return float(np.round(np.median(x), -4))


def report(label, **world):
    build_world(**world)
    wa, sa, ra, ba, _ = run("A")
    wb, sb, rb, bb, _ = run("B")
    print(f"== {label}")
    print(f"average savings rate        A uncoordinated: {ra.mean():.1%}   B yours-mine-ours: {rb.mean():.1%}")
    print(f"median net worth at yr 20   A: {med(wa):,.0f}   B: {med(wb):,.0f}")
    print(f"gap of the medians: {med(wb) - med(wa):,.0f}   median per-couple gap: {med(wb - wa):,.0f}   B richer in {(wb > wa).mean():.1%}")
    print(f"stress years (any card debt)   A mean {sa.mean():.1f}   B mean {sb.mean():.2f}  (B zero in {(sb == 0).mean():.0%})")
    print(f"stress years (>$5k card debt)  A mean {ba.mean():.1f}   B mean {bb.mean():.2f}  (B zero in {(bb == 0).mean():.0%})")
    print(f"p10/p90 net worth  A: {np.percentile(wa,10):,.0f} / {np.percentile(wa,90):,.0f}   B: {np.percentile(wb,10):,.0f} / {np.percentile(wb,90):,.0f}")


if __name__ == "__main__":
    print("20,000 couples x 20 years, $130k combined pay, saver + spender")
    report("MAIN: today's dollars, a surprise bill every ~2 years")
    report("future dollars (2.5% inflation), same world", nominal=True)
    report("today's dollars, no surprise bills at all", shock_rate=0.0)
    report("future dollars, no surprise bills", nominal=True, shock_rate=0.0)
    report("today's dollars, bills 0.8 a year", shock_rate=0.8)
    report("today's dollars, bills 0.3 a year", shock_rate=0.3)
