"""
The Simulated Hours - Why Buying Your "Dream House" Makes You Less Happy
20,000 simulated 30-year lives of ONE household that could buy either house:
  DREAM:  a big $575k house further out (45 min each way to work)
  MODEST: a smaller $400k house closer in (15 min each way)
Same income, same starting savings, same markets, same layoffs, same repair luck.
Plain numpy, fixed seed. Everything reported in today's dollars (inflation removed).
MODEL - NOT A FORECAST - NOT FINANCIAL ADVICE
"""
import numpy as np

SEED, N, YEARS = 2026, 20_000, 30
rng = np.random.default_rng(SEED)

# ---- household (identical in both lives) ----
GROSS_INCOME = 140_000          # household, before tax
TAKE_HOME_SHARE = 0.75          # after income and payroll tax (rough)
OTHER_LIVING = 40_000           # food, cars, kids, holidays: grows with raises in both lives
START_CASH = 90_000             # savings on moving day
MORTGAGE_RATE = 0.065           # 30-year fixed, nominal
DOWN = 0.10                     # 10% down in both lives
CLOSING = 0.03                  # closing costs, share of price
PROP_TAX, INSURANCE = 0.011, 0.004   # per year, share of home value
MAINTENANCE = 0.01              # per year, share of home value (the classic 1% rule)
WORK_DAYS = 230

HOUSES = {
    #          price    one-way commute (min)  extra yearly running costs of size (utilities, furnishing, yard)
    "dream":  (575_000, 45, 3_000),
    "modest": (400_000, 15, 0),
}
COST_PER_EXTRA_MILE = 0.30      # fuel + wear only (generous to the dream house; IRS rate is higher)
MILES_PER_MIN = 0.55            # ~33 mph average door to door

# ---- shared world: both lives see the SAME random draws ----
INFLATION = 0.025
STOCK_REAL_MEAN, STOCK_REAL_SD = 0.05, 0.16
HOUSE_REAL_MEAN, HOUSE_REAL_SD = 0.01, 0.06       # real house-price growth per year
RAISE_MEAN, RAISE_SD = 0.012, 0.03
JOB_LOSS_PROB, JOB_LOSS_HIT = 0.04, 0.5           # a year where the household loses half its pay
REPAIR_PROB, REPAIR_SIZE = 0.06, 0.04             # surprise repair (roof, HVAC, foundation) as share of home value
DEBT_RATE = 0.12                                  # cards / personal loans, nominal-ish, applied as real cost
MODEST_ENJOYS = 0.5    # the modest household SPENDS half of its monthly advantage on life (trips, help, fun)
                       # and invests only the other half - so the comparison is not 'modest = monk'

stock = rng.normal(STOCK_REAL_MEAN, STOCK_REAL_SD, (N, YEARS))
house_g = rng.normal(HOUSE_REAL_MEAN, HOUSE_REAL_SD, (N, YEARS))
raises = rng.normal(RAISE_MEAN, RAISE_SD, (N, YEARS))
job_loss = rng.random((N, YEARS)) < JOB_LOSS_PROB
repair = rng.random((N, YEARS)) < REPAIR_PROB


def annual_payment(loan, rate, years=30):
    m = rate / 12
    return loan * m / (1 - (1 + m) ** (-years * 12)) * 12


def life(name, enjoy=0.0):
    price, commute_min, size_costs = HOUSES[name]
    loan0 = price * (1 - DOWN)
    pay_nominal = annual_payment(loan0, MORTGAGE_RATE)     # fixed in dollars, shrinks in real terms
    cash = np.full(N, START_CASH - price * (DOWN + CLOSING), float)
    home_value = np.full(N, float(price))
    balance = loan0                                         # nominal balance, same in every run
    income = np.full(N, float(GROSS_INCOME))
    other = np.full(N, float(OTHER_LIVING) + enjoy)
    price_level = 1.0
    ever_debt = cash < 0
    tight_years = np.zeros(N)
    housing_share_y1 = None
    out_of_pocket = np.zeros(N)            # everything paid for the house except principal (real $)
    commute_hours = 2 * commute_min / 60 * WORK_DAYS * YEARS
    commute_cost = 2 * commute_min * MILES_PER_MIN * COST_PER_EXTRA_MILE * WORK_DAYS
    for t in range(YEARS):
        take_home = income * TAKE_HOME_SHARE * np.where(job_loss[:, t], JOB_LOSS_HIT, 1.0)
        interest = balance * MORTGAGE_RATE
        principal = pay_nominal - interest
        balance -= principal
        mortgage_real = pay_nominal / price_level
        running = home_value * (PROP_TAX + INSURANCE + MAINTENANCE) + size_costs
        surprise = np.where(repair[:, t], home_value * REPAIR_SIZE, 0.0)
        housing = mortgage_real + running + surprise
        out_of_pocket += interest / price_level + running + surprise
        if t == 0:
            housing_share_y1 = np.median((mortgage_real + running) / (income * TAKE_HOME_SHARE))
        spend_other = np.where(job_loss[:, t], other * 0.85, other)   # trim a bit in a bad year
        left = take_home - housing - commute_cost - spend_other
        tight_years += left < 0.05 * take_home      # under 5% of take-home left over = a tight year
        cash += left
        cash *= 1 + np.where(cash >= 0, stock[:, t], DEBT_RATE)
        ever_debt |= cash < 0
        home_value *= 1 + house_g[:, t]
        g = raises[:, t]
        income *= 1 + g
        other *= 1 + 0.5 * np.maximum(g, 0)          # half of every raise drifts into lifestyle, in both lives
        price_level *= 1 + INFLATION
    equity = home_value - max(balance, 0) / price_level
    net_worth = cash + equity          # full home value, no selling costs (generous to the bigger house)
    return dict(net=net_worth, cash=cash, equity=equity, debt=ever_debt, tight=tight_years,
                share1=housing_share_y1, hours=commute_hours, commute_cost=commute_cost,
                oop=out_of_pocket, pay=pay_nominal)


def year1_cost(name):
    price, commute_min, size_costs = HOUSES[name]
    return (annual_payment(price * (1 - DOWN), MORTGAGE_RATE) + price * (PROP_TAX + INSURANCE + MAINTENANCE)
            + size_costs + 2 * commute_min * MILES_PER_MIN * COST_PER_EXTRA_MILE * WORK_DAYS)

GAP1 = year1_cost("dream") - year1_cost("modest")
D, M = life("dream"), life("modest", enjoy=MODEST_ENJOYS * GAP1)
r = lambda x, k=-3: round(float(x), k)

print("year-1 housing cost / take-home (median)  dream:", r(D['share1']*100, 1), "%  modest:", r(M['share1']*100, 1), "%")
print("extra monthly cost of dream in year 1 (housing + commute):", r(GAP1 / 12, -1),
      "  (modest household spends", r(MODEST_ENJOYS * GAP1 / 12, -1), "/mo of it on life)")
print("extra commute hours over 30 yrs:", r(D['hours'] - M['hours'], -2),
      " = full-time work years:", r((D['hours'] - M['hours']) / 2080, 1))
print("extra commute hours per week:", r((D['hours'] - M['hours']) / YEARS / 46, 1))
print("non-principal money poured into the house over 30 yrs (median, real)  dream:", r(np.median(D['oop']), -4),
      " modest:", r(np.median(M['oop']), -4), " gap:", r(np.median(D['oop'] - M['oop']), -4))
print("median net worth yr 30 (full home value counted)  dream:", r(np.median(D['net']), -4),
      " modest:", r(np.median(M['net']), -4))
print("   of which invested cash   dream:", r(np.median(D['cash']), -4), " modest:", r(np.median(M['cash']), -4))
print("   of which home equity     dream:", r(np.median(D['equity']), -4), " modest:", r(np.median(M['equity']), -4))
print("share of lives where dream ends with more net worth:", r((D['net'] > M['net']).mean()*100, 1), "%")
hot = np.mean(house_g, 1) > np.percentile(np.mean(house_g, 1), 90)
print("   ...in the hottest 10% of housing markets:", r((D['net'][hot] > M['net'][hot]).mean()*100, 1), "%")
print("ever forced into card/loan debt  dream:", r(D['debt'].mean()*100, 1), "%  modest:", r(M['debt'].mean()*100, 1), "%")
print("median 'tight' years (<5% of take-home left)  dream:", np.median(D['tight']), " modest:", np.median(M['tight']))
for q in (10, 50, 90):
    print(f"p{q} net worth  dream:", r(np.percentile(D['net'], q), -4), " modest:", r(np.percentile(M['net'], q), -4))
print("median paired gap in net worth (modest - dream):", r(np.median(M['net'] - D['net']), -4))
print("median extra equity in the dream house:", r(np.median(D['equity'] - M['equity']), -4),
      "  median invested-cash shortfall:", r(np.median(M['cash'] - D['cash']), -4))
