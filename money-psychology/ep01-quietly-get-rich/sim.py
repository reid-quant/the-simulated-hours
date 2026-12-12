"""
The Simulated Hours - Psychology of People Who Quietly Get Rich
20,000 simulated 30-year careers: a high-income visible spender vs a
median-income quiet-wealth builder. Plain numpy, fixed seed.
All money is in today's dollars (inflation removed).
MODEL - NOT A FORECAST - NOT FINANCIAL ADVICE
"""
import numpy as np

SEED, N, YEARS = 2026, 20_000, 30
rng = np.random.default_rng(SEED)

# ---- shared world (both people live through the SAME markets and luck) ----
REAL_RETURN_MEAN, REAL_RETURN_SD = 0.05, 0.16      # diversified stock-heavy fund, real
JOB_LOSS_PROB = 0.04                                # chance per year of a year with no pay
RAISE_MEAN, RAISE_SD = 0.015, 0.03                  # real raise per year
PROMO_PROB, PROMO_SIZE = 0.08, 0.12                 # occasional promotion bump
DEBT_RATE = 0.12                                    # blended loan / card rate when savings run out
JOB_LOSS_CUT = 0.25                                 # people trim spending in a year with no pay

market = rng.normal(REAL_RETURN_MEAN, REAL_RETURN_SD, (N, YEARS))
raise_shock = rng.normal(RAISE_MEAN, RAISE_SD, (N, YEARS))
promo = rng.random((N, YEARS)) < PROMO_PROB
job_loss = rng.random((N, YEARS)) < JOB_LOSS_PROB

def career(start_income, save_rate, creep, fee, raise_boost=0.0):
    """creep = share of every raise that goes into a bigger lifestyle."""
    income = np.full(N, start_income, float)
    spend = income * (1 - save_rate)
    wealth = np.zeros(N)
    path = np.zeros((N, YEARS))
    earned = np.zeros(N)
    ever_in_debt = np.zeros(N, bool)
    for t in range(YEARS):
        pay = np.where(job_loss[:, t], 0.0, income)
        earned += pay
        this_spend = np.where(job_loss[:, t], spend * (1 - JOB_LOSS_CUT), spend)
        wealth += pay - this_spend                       # what is left over gets invested
        r = np.where(wealth >= 0, market[:, t] - fee, DEBT_RATE)
        wealth *= 1 + r
        ever_in_debt |= wealth < 0
        path[:, t] = wealth
        # next year's pay and lifestyle
        growth = raise_shock[:, t] + raise_boost + np.where(promo[:, t], PROMO_SIZE, 0.0)
        new_income = income * (1 + growth)
        raise_amt = new_income - income
        spend = spend + np.where(raise_amt > 0, creep * raise_amt, (1 - save_rate) * raise_amt)
        income = new_income
    career.final_save_rate = np.median(1 - spend / income)
    return path, earned, ever_in_debt

# Visible spender: earns ~1.6x the median, gets bigger raises, starts saving a respectable 15%,
# but lets 90% of every raise become lifestyle (car, house, holidays) and pays 1% in fees
A_path, A_earned, A_debt = career(start_income=95_000, save_rate=0.15, creep=0.90, fee=0.010, raise_boost=0.005)
A_final_rate = career.final_save_rate
# Quiet builder: median pay, 20% automated, lets only half of each raise into lifestyle, fees near zero
B_path, B_earned, B_debt = career(start_income=60_000, save_rate=0.20, creep=0.50, fee=0.0005)
B_final_rate = career.final_save_rate

A_end, B_end = A_path[:, -1], B_path[:, -1]
b_wins = (B_end > A_end).mean()
ahead = B_path > A_path
cross = np.where(ahead.any(1), ahead.argmax(1) + 1, np.nan)

# what fees alone cost the quiet builder if they had paid 1% instead
B_fee_path, _, _ = career(60_000, 0.20, 0.50, 0.010)
fee_cost = np.median(B_end) - np.median(B_fee_path[:, -1])

print("median lifetime pay   A:", round(np.median(A_earned), -4), " B:", round(np.median(B_earned), -4))
print("median wealth yr 30   A:", round(np.median(A_end), -4), " B:", round(np.median(B_end), -4))
print("share of careers where B ends richer:", round(b_wins * 100, 1), "%")
print("median year B pulls ahead:", np.nanmedian(cross))
print("A ahead at year 5 in % of careers:", round((A_path[:,4] > B_path[:,4]).mean()*100,1))
print("median wealth yr 5   A:", round(np.median(A_path[:,4]),-3), " B:", round(np.median(B_path[:,4]),-3))
print("median wealth yr 10  A:", round(np.median(A_path[:,9]),-3), " B:", round(np.median(B_path[:,9]),-3))
print("A ever in debt:", round(A_debt.mean() * 100, 1), "%   B ever in debt:", round(B_debt.mean() * 100, 1), "%")
print("cost of 1% fee to B over 30 yrs (median):", round(fee_cost, -4))
for q in (10, 50, 90):
    print(f"p{q}  A:", round(np.percentile(A_end, q), -4), " B:", round(np.percentile(B_end, q), -4))

# fairer "two strangers" check: pair each quiet builder with a random spender (different luck)
shuffled_A = A_end[rng.permutation(N)]
print("same luck, B richer:", round(b_wins * 100, 2), "%   different luck, B richer:", round((B_end > shuffled_A).mean() * 100, 1), "%")
# how much of the spender's extra lifetime pay is left at year 30
extra_pay = np.median(A_earned - B_earned)
print("spender's extra lifetime pay (median):", round(extra_pay, -4))
print("savings rate in year 30 (median)  A:", round(A_final_rate*100,1), "%  B:", round(B_final_rate*100,1), "%")
