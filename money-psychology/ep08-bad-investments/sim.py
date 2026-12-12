"""
The Simulated Hours - Why People Refuse to Walk Away From Bad Investments
20,000 simulated ten-year paths of one troubled $50,000 position.
Plain numpy, fixed seed. MODEL - NOT A FORECAST - NOT FINANCIAL ADVICE

Setup:
- Every path starts with $50,000 in a position that has just gone bad.
- About 30% are genuine turnarounds (they drift upward), about 70% slowly
  bleed out (they drift downward). Nobody knows in advance which one they hold.
- Person one (holder) refuses to sell. The video uses the holder who holds
  all ten years and never sells. Two other holders are printed for
  comparison: one who sells the first time the position is back to $50,000
  (that reading makes holding win, which is why the video does not use it),
  and one who waits for even only after a 25% drop.
- Person two (cutter) follows a rule written on day one: sell if the position
  falls 25% below $50,000, or if it is still below $50,000 after two years.
  The cash goes into a diversified index.
- Index: the script calls it "a steady eight-percent index", so the main run
  grows it at 8% a year with no ups and downs. A second run gives the index
  normal stock-market swings (16% a year) as an honesty check.

Parameter choices (guesses, set once before looking at the results):
- Turnaround drift +12%/yr, bleed-out drift -8%/yr, both with 35%/yr
  volatility (single troubled stocks swing hard). Checked monthly.
"""
import numpy as np

SEED, N, YEARS, STEPS = 2026, 20_000, 10, 12
START = 50_000
P_RECOVER = 0.30
MU_RECOVER, MU_BLEED, VOL = 0.12, -0.08, 0.35
INDEX_RETURN, INDEX_VOL_ALT = 0.08, 0.16
STOP_LOSS, TIME_STOP_MONTHS = 0.25, 24

T = YEARS * STEPS
dt = 1 / STEPS


def run(index_vol, seed=SEED):
    rng = np.random.default_rng(seed)
    recover = rng.random(N) < P_RECOVER
    mu = np.where(recover, MU_RECOVER, MU_BLEED)[:, None]
    z = rng.standard_normal((N, T))
    # position value path (geometric Brownian motion, monthly)
    logret = (mu - 0.5 * VOL**2) * dt + VOL * np.sqrt(dt) * z
    pos = START * np.exp(np.cumsum(logret, axis=1))
    # index monthly growth factors (same market for both people on a path)
    zi = rng.standard_normal((N, T))
    idx_log = (np.log1p(INDEX_RETURN) - 0.5 * index_vol**2 * 0) * dt
    if index_vol > 0:
        # arithmetic mean 8%/yr, volatility index_vol
        idx_log = (np.log1p(INDEX_RETURN) - 0.5 * index_vol**2) * dt + index_vol * np.sqrt(dt) * zi
    idx_growth = np.exp(idx_log) * np.ones((N, T))
    # cumulative index growth from month m (exclusive) to the end
    cum = np.cumprod(idx_growth[:, ::-1], axis=1)[:, ::-1]  # cum[:, m] = growth from month m to end
    cum = np.concatenate([cum, np.ones((N, 1))], axis=1)

    months = np.arange(1, T + 1)
    rows = np.arange(N)
    # holder variants:
    #  "never"  : holds the whole decade waiting (never sells)
    #  "even0"  : sells the first month the position is back to START or above
    #  "even25" : starts waiting for even only after a 25% drop, then sells at even
    holder_variants = {"never": pos[:, -1]}
    for name, arm in [("even0", 0.0), ("even25", 0.25)]:
        armed = np.maximum.accumulate(pos <= START * (1 - arm), axis=1) if arm else np.ones_like(pos, bool)
        ev = armed & (pos >= START)
        hit = ev.any(axis=1)
        m = ev.argmax(axis=1)
        holder_variants[name] = np.where(hit, pos[rows, m] * cum[rows, np.minimum(m + 1, T)], pos[:, -1])
    even = pos >= START
    h_hit = even.any(axis=1)
    h_m = np.where(h_hit, even.argmax(axis=1), -1)
    holder = np.where(h_hit, pos[rows, h_m] * cum[rows, h_m + 1], pos[:, -1])

    # cutter: sells on -25%, or if still below START at month 24
    trig = (pos <= START * (1 - STOP_LOSS)) | ((months == TIME_STOP_MONTHS) & (pos < START))
    # if back to even before either trigger, cutter keeps holding (rule only
    # triggers on losses); after month 24 above water they also just hold.
    c_hit = trig.any(axis=1)
    c_m = np.where(c_hit, trig.argmax(axis=1), -1)
    sell_val = np.where(c_hit, np.minimum(pos[rows, c_m], pos[rows, c_m]), 0)
    cutter = np.where(c_hit, sell_val * cum[rows, c_m + 1], pos[:, -1])

    return dict(recover=recover, holder=holder, variants=holder_variants, cutter=cutter, h_hit=h_hit,
                c_hit=c_hit, c_m=c_m, sell_val=sell_val, pos=pos)


def report(r, label):
    h, c = r["holder"], r["cutter"]
    under_h = (h < START).mean()
    print(f"--- {label} ---")
    print(f"paths: {N:,}  turnarounds: {r['recover'].mean():.1%}")
    print(f"holder median after 10y: ${np.median(h):,.0f}")
    print(f"holder below $50,000 after 10y: {under_h:.1%}")
    print(f"holder never got back to even in 10y: {(~r['h_hit']).mean():.1%}")
    print(f"cutter median after 10y: ${np.median(c):,.0f}")
    print(f"cutter below $50,000 after 10y: {(c < START).mean():.1%}")
    print(f"median gap (cutter - holder): ${np.median(c - h):,.0f}")
    print(f"gap of medians: ${np.median(c) - np.median(h):,.0f}")
    print(f"cutter ahead: {(c > h).mean():.1%}   holder ahead: {(h > c).mean():.1%}")
    print(f"cutter sold: {r['c_hit'].mean():.1%}  "
          f"by stop-loss: {(r['c_hit'] & (r['sell_val'] <= START*0.75+1)).mean():.1%}  "
          f"median sale value: ${np.median(r['sell_val'][r['c_hit']]):,.0f}  "
          f"median sale month: {np.median(r['c_m'][r['c_hit']]+1):.0f}")
    rec = r["recover"]
    print(f"among turnarounds, holder ahead: {(h[rec] > c[rec]).mean():.1%}; "
          f"among bleeders, holder ahead: {(h[~rec] > c[~rec]).mean():.1%}")
    print(f"$37,500 at 8% for 8 years: ${37_500*1.08**8:,.0f}")
    print()


def variants(r, label):
    c = r["cutter"]
    print(f"=== {label}: the result depends on what the holder does ===")
    print(f"cutter median after 10y: ${np.median(c):,.0f}")
    for name, desc in [("never", "holds all ten years, never sells"),
                       ("even0", "sells the first time it is back to $50,000"),
                       ("even25", "waits for even only after a 25% drop")]:
        h = r["variants"][name]
        print(f"holder {desc}: median ${np.median(h):,.0f}, below $50k {np.mean(h < START):.0%}, "
              f"cutter ahead {np.mean(c > h):.0%}, holder ahead {np.mean(h > c):.1%}, same result (cutter's rule never fired) {np.mean(h == c):.1%}, median gap ${np.median(c - h):,.0f}, "
              f"gap of medians ${np.median(c) - np.median(h):,.0f}")
    print()


if __name__ == "__main__":
    main = run(0.0)
    variants(main, "Main run: steady 8% index (script's setup)")
    alt = run(INDEX_VOL_ALT)
    variants(alt, "Check: index with normal market swings (16%/yr)")
    print("Detail for the literal reading (holder sells the first time it is back to even):")
    report(main, "steady 8% index")
