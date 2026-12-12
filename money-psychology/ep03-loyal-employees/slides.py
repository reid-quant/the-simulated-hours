"""Code-drawn slides for 'Why Loyal Employees Quietly Lose $350,000'.
Renders the D slides and the Channel End Card at 1920x1080 from sim.py (fixed seed),
plus stamp(): puts a LESSON / research-credit header on a generated still.
Usage: python3 slides.py <sim.py path> <out dir>
       python3 slides.py --stamp <in.png> "<HEADER>" <out.png>
"""
import sys, os, io, contextlib, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
CREAM, INK, CHAR = "#F3ECDC", "#141414", "#14181F"
GREEN, RED, GOLD, MUTED, GREY = "#1FA855", "#D92626", "#EAB308", "#8A8270", "#B9AF98"
GRID = "#D9CFB8"

def font(size, kind="bold"):
    c = {"bold": ["/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
         "reg": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
         "mono": ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]}[kind]
    for p in c:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def stamp(src, text, dst):
    """Stamp a header top-center on a still (cream ink plate so it reads on any scene)."""
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im); f = font(64)
    x0, y0, x1, y1 = d.textbbox((W // 2, 60), text, font=f, anchor="mt")
    d.rounded_rectangle([x0 - 34, y0 - 20, x1 + 34, y1 + 20], radius=14, fill=CREAM, outline=INK, width=5)
    d.text((W // 2, 60), text, font=f, fill=INK, anchor="mt")
    im.save(dst)

if len(sys.argv) > 1 and sys.argv[1] == "--stamp":
    stamp(sys.argv[2], sys.argv[3], sys.argv[4]); sys.exit()

SIM, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# ---------------- model data (all numbers from sim.py) ----------------
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(SIM).read(), ns)
med = lambda x: float(np.median(x))
S_earned, M_earned = ns["S_earned"], ns["M_earned"]
gap_pay = med(M_earned - S_earned)
gap_wealth = med(ns["M_wealth"][:, -1] - ns["S_wealth"][:, -1])
cum = np.median(np.cumsum(ns["M_cash"] - ns["S_cash"], axis=1), axis=0)   # by age 26..65
careful_gap = med(ns["wb"][:, -1] - ns["S_wealth"][:, -1])
careful_win = float((ns["wb"][:, -1] > ns["S_wealth"][:, -1]).mean())
early_gap = med(ns["e6"] - S_earned)
weak = med(ns["career"](mover=True, premium_shift=-0.02)[0] - S_earned)
hot = med(ns["career"](mover=True, premium_shift=0.02)[0] - S_earned)
breakeven = ns["mid"] * 100
old = ns["base_raise"].copy(); ns["base_raise"][:] = old + 0.005
half_pt = med(ns["career"](mover=False)[0] - M_earned); ns["base_raise"][:] = old
sw = ns["switch"] & (np.arange(ns["YEARS"]) < ns["SWITCH_UNTIL"])
losing_switch = float((ns["premium"][sw] < 0).mean())
losing_mover = float(((ns["premium"] < 0) & ns["switch"] & (np.arange(ns["YEARS"]) < ns["SWITCH_UNTIL"])).any(1).mean())

def money(v):
    return f"${v/1e6:.2f}M" if abs(v) >= 1e6 else f"${v/1e3:.0f}K"
def k(v):  # rounded for speech, as in the script
    return f"${round(v / 1e4) * 10:.0f}K"

# ---------------- helpers ----------------
def base(dark=False):
    im = Image.new("RGB", (W, H), CHAR if dark else CREAM)
    return im, ImageDraw.Draw(im)
def header(d, text, dark=False, y=70):
    d.text((W // 2, y), text, font=font(84), fill=CREAM if dark else INK, anchor="mt")
def sub(d, text, dark=False):
    d.text((W // 2, 205), text, font=font(32, "reg"), fill="#9AA3B2" if dark else MUTED, anchor="mm")
def footer(d, dark=False):
    d.text((W // 2, H - 48), "MODEL · NOT FINANCIAL ADVICE", font=font(24, "reg"),
           fill="#7C8594" if dark else MUTED, anchor="mb")
def ctext(d, xy, text, size, fill, kind="bold", anchor="mm"):
    d.text(xy, text, font=font(size, kind), fill=fill, anchor=anchor)
def person(d, cx, cy, s, color):
    r = s * 0.22
    d.ellipse([cx - r, cy - s * 0.5, cx + r, cy - s * 0.5 + 2 * r], fill=color)
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.02, cx + s * 0.32, cy + s * 0.5], radius=int(s * 0.18), fill=color)
def icon_grid(d, n, cols, highlight, box, color_hi, color_lo=GREY):
    x0, y0, x1, y1 = box; rows = math.ceil(n / cols)
    s = min((x1 - x0) / cols, (y1 - y0) / rows)
    gx = x0 + ((x1 - x0) - s * cols) / 2; gy = y0 + ((y1 - y0) - s * rows) / 2
    for i in range(n):
        r, c = divmod(i, cols)
        person(d, gx + s * c + s / 2, gy + s * r + s / 2, s * 0.85, color_hi if i < highlight else color_lo)
def bars(d, items, vmax, box, fmt=money, dark=False, bw=300):
    x0, y0, x1, y1 = box; n = len(items); gap = (x1 - x0 - n * bw) / (n + 1)
    ink = CREAM if dark else INK
    for j, (lab, val, col, show) in enumerate(items):
        bx = x0 + gap + j * (bw + gap); top = y1 - (y1 - y0) * val / vmax
        if show:
            d.rectangle([bx, top, bx + bw, y1], fill=col); ctext(d, (bx + bw / 2, top - 50), fmt(val), 66, col)
        else:
            d.rectangle([bx, top, bx + bw, y1], outline=col, width=8)
        ctext(d, (bx + bw / 2, y1 + 50), lab, 36, ink)
    d.line([x0, y1, x1, y1], fill=ink, width=5)

slides = {}
def slide(fn):
    slides[fn.__name__.upper()] = fn; return fn

@slide
def d001():
    im, d = base(); header(d, "20,000 CAREERS"); sub(d, "40 YEARS EACH · AGE 25 TO 65 · SAME LUCK IN BOTH LIVES")
    x0, y0, cw, ch = 260, 260, 1400, 660
    rng = np.random.default_rng(7); hi = set(rng.choice(20000, 60, replace=False))
    for i in range(20000):
        r, c = divmod(i, 200); x = x0 + c * cw / 200; y = y0 + r * ch / 100
        d.rectangle([x, y, x + 3, y + 3], fill=GREEN if i in hi else "#A89F88")
    footer(d); return im

@slide
def d002():
    im, d = base(); header(d, f"+{k(gap_pay)} EARNED"); sub(d, "LIFETIME PAY, TODAY'S DOLLARS (MEDIAN)")
    bars(d, [("LOYAL", med(S_earned), GREY, True), ("MOVER", med(M_earned), GREEN, True)], 4.0e6, (460, 320, 1460, 880))
    footer(d); return im

def earned_vs_kept(title, dark):
    im, d = base(dark); header(d, title, dark); sub(d, "THE MOVER VS THE LOYAL STAYER, AT 65 (MEDIAN)", dark)
    bars(d, [("EXTRA PAY EARNED", gap_pay, GREEN, True), ("EXTRA WEALTH KEPT", gap_wealth, RED, True)], 320e3,
         (360, 320, 1560, 880), fmt=lambda v: "+" + k(v), dark=dark, bw=380)
    footer(d, dark); return im

@slide
def d003():
    return earned_vs_kept(f"ONLY +{k(gap_wealth)} RICHER", False)

def cum_chart(d, upto, title, mark_age):
    header(d, title); sub(d, "TOTAL PAY GAP SO FAR: MOVER MINUS LOYAL STAYER (MEDIAN)")
    x0, y0, x1, y1 = 260, 290, 1660, 870
    ages = np.arange(26, 66); vmax = 300e3
    X = lambda a: x0 + (x1 - x0) * (a - 25) / 40; Y = lambda v: y1 - (y1 - y0) * v / vmax
    for t in (100e3, 200e3, 300e3):
        d.line([x0, Y(t), x1, Y(t)], fill=GRID, width=2); ctext(d, (x0 - 18, Y(t)), money(t), 26, INK, "reg", "rm")
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    for a in (25, 35, 45, 55, 65):
        ctext(d, (X(a), y1 + 30), f"AGE {a}", 26, INK, "reg")
    pts = [(X(25), Y(0))] + [(X(a), Y(max(v, 0))) for a, v in zip(ages, cum) if a <= upto]
    d.line(pts, fill=RED, width=9, joint="curve")
    v = cum[mark_age - 26]; cx, cy = X(mark_age), Y(max(v, 0))
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], outline=GOLD, width=7)
    ctext(d, (cx - 60, cy - 70), money(round(v, -4)), 54, RED, anchor="rm")

@slide
def d004():
    im, d = base(); cum_chart(d, 35, "$10K BY 35", 35); footer(d); return im

@slide
def d005():
    im, d = base(); cum_chart(d, 65, f"{k(cum[-1])} BY 65", 65); footer(d); return im

@slide
def d006():
    im, d = base(); header(d, "UNDER HALF A POINT")
    sub(d, "EXTRA RAISE PER YEAR THE LOYAL STAYER NEEDS TO MATCH THE MOVER")
    x0, x1, y = 360, 1560, 560
    d.line([x0, y, x1, y], fill=INK, width=6)
    for i in range(11):
        x = x0 + (x1 - x0) * i / 10; big = i % 5 == 0
        d.line([x, y - (40 if big else 22), x, y + (40 if big else 22)], fill=INK, width=5 if big else 3)
        if big: ctext(d, (x, y + 80), f"{i/10:.1f} PT", 36, INK)
    xb = x0 + (x1 - x0) * breakeven; d.rectangle([x0, y - 30, xb, y + 30], fill=GREEN)
    ctext(d, (xb, y - 110), f"{breakeven:.2f} PT", 72, GREEN)
    footer(d); return im

@slide
def d007():
    im, d = base(); header(d, f"+{k(half_pt)} AHEAD"); sub(d, "LIFETIME PAY: STAYER WITH +0.5 PT ON EVERY RAISE VS THE MOVER (MEDIAN)")
    bars(d, [("MOVER", med(M_earned), GREY, True), ("STAYER +0.5 PT", med(M_earned) + half_pt, GREEN, True)], 4.0e6, (460, 320, 1460, 880))
    footer(d); return im

def timeline(d, moves, years=10, label="YEAR"):
    x0, x1, y = 260, 1660, 600
    d.line([x0, y, x1, y], fill=INK, width=6)
    for i in range(years + 1):
        x = x0 + (x1 - x0) * i / years; d.line([x, y - 22, x, y + 22], fill=INK, width=3)
    ctext(d, (x0, y + 70), f"{label} 0", 34, INK); ctext(d, (x1, y + 70), f"{label} {years}", 34, INK)
    for j, t in enumerate(moves):
        x = x0 + (x1 - x0) * t / years
        d.rectangle([x - 34, y - 150, x + 34, y - 60], fill=GREEN, outline=INK, width=4)
        d.polygon([(x - 44, y - 150), (x, y - 190), (x + 44, y - 150)], fill=INK)

@slide
def d008():
    im, d = base(); header(d, "7 JOBS IN 10 YEARS"); sub(d, "A TYPICAL YOUNG WORKER'S FIRST DECADE · TOPEL & WARD 1992")
    timeline(d, [0, 1.2, 2.6, 4.0, 5.6, 7.3, 9.0]); footer(d); return im

@slide
def d009():
    im, d = base(); header(d, "MOVES IN YEARS 1-7 ONLY"); sub(d, "THEN LOYAL FOR THE REST OF A 40-YEAR CAREER")
    x0, x1, y = 260, 1660, 600
    d.rectangle([x0, y - 14, x0 + (x1 - x0) * 7 / 40, y + 14], fill=GREEN)
    d.rectangle([x0 + (x1 - x0) * 7 / 40, y - 14, x1, y + 14], fill=GREY)
    for a, lab in ((0, "AGE 25"), (7, "AGE 32"), (40, "AGE 65")):
        ctext(d, (x0 + (x1 - x0) * a / 40, y + 70), lab, 34, INK)
    for t in (3, 6):
        x = x0 + (x1 - x0) * t / 40
        d.rectangle([x - 30, y - 140, x + 30, y - 60], fill=GREEN, outline=INK, width=4)
        d.polygon([(x - 40, y - 140), (x, y - 175), (x + 40, y - 140)], fill=INK)
    footer(d); return im

@slide
def d009b():
    im, d = base(); header(d, f"+{k(early_gap)}"); sub(d, "LIFETIME PAY GAIN FROM EARLY MOVES ONLY (MEDIAN)")
    bars(d, [("EARLY MOVES ONLY", early_gap, GREEN, True)], 320e3, (560, 320, 1360, 880), fmt=lambda v: "+" + k(v), bw=420)
    footer(d); return im

@slide
def d010():
    im, d = base(); header(d, "ALMOST HALF"); sub(d, "LIFETIME PAY GAIN VS THE LOYAL STAYER (MEDIAN)")
    bars(d, [("EARLY MOVES ONLY", early_gap, GREEN, True), ("MOVING UNTIL 40", gap_pay, GREY, True)], 320e3,
         (360, 320, 1560, 880), fmt=lambda v: "+" + k(v), bw=380)
    footer(d); return im

@slide
def d011():
    im, d = base(); header(d, "1 IN 3"); sub(d, f"JOB SWITCHES THAT PAID LESS THAN STAYING ({losing_switch*100:.0f}%)")
    icon_grid(d, 3, 3, 1, (460, 330, 1460, 860), RED, GREY); footer(d); return im

@slide
def d012():
    im, d = base(); header(d, "4 IN 5"); sub(d, f"MOVERS WITH AT LEAST ONE LOSING SWITCH ({losing_mover*100:.0f}%)")
    icon_grid(d, 5, 5, 4, (260, 360, 1660, 840), RED, GREY); footer(d); return im

@slide
def d013():
    im, d = base(); header(d, f"{k(weak)} TO {k(hot)}"); sub(d, "MOVER'S LIFETIME PAY GAIN BY JOB MARKET (MEDIAN)")
    bars(d, [("SLUGGISH", weak, GREY, True), ("NORMAL", gap_pay, GREEN, True), ("HOT", hot, GOLD, True)], 600e3,
         (260, 320, 1660, 880), fmt=lambda v: "+" + k(v), bw=320)
    footer(d); return im

@slide
def d014():
    return earned_vs_kept(f"+{k(gap_pay)} EARNED, +{k(gap_wealth)} KEPT", True)

@slide
def d015():
    im, d = base(); header(d, f"+{k(careful_gap)} RICHER"); sub(d, "EXTRA WEALTH AT 65 VS THE LOYAL STAYER (MEDIAN)")
    bars(d, [("CARELESS MOVER", gap_wealth, RED, True), ("CAREFUL MOVER", careful_gap, GREEN, True)], 400e3,
         (360, 320, 1560, 880), fmt=lambda v: "+" + k(v), bw=380)
    footer(d); return im

@slide
def d016():
    im, d = base(); header(d, "4 IN 5"); sub(d, f"CAREERS WHERE THE CAREFUL MOVER RETIRES RICHER ({careful_win*100:.0f}%)")
    icon_grid(d, 5, 5, 4, (260, 360, 1660, 840), GREEN, GREY); footer(d); return im

ITEMS = ["CHECK YOUR MARKET VALUE YEARLY", "STAY ON PURPOSE", "BUILD REAL LEVERAGE", "MOVE WHILE IT'S CHEAP", "BANK HALF OF EVERY JUMP"]
def checklist(n_on):
    im, d = base(); header(d, "THE PLAYBOOK")
    for j, t in enumerate(ITEMS):
        y = 250 + j * 140; on = j < n_on
        d.rounded_rectangle([440, y, 520, y + 80], radius=12, outline=INK if on else GREY, width=6)
        if on: d.line([(458, y + 42), (476, y + 62), (506, y + 18)], fill=GREEN, width=10)
        d.text((570, y + 40), t, font=font(54), fill=INK if on else GREY, anchor="lm")
    footer(d); return im

@slide
def d017(): return checklist(2)
@slide
def d018(): return checklist(5)

@slide
def d019():
    im, d = base(); header(d, "CODE BELOW")
    ctext(d, (W // 2, 430), "RUN 12 DEC 2026 · SEED 2026 · 20,000 CAREERS", 44, INK, "mono")
    ctext(d, (W // 2, 560), "github.com/reid-quant/the-simulated-hours", 52, GREEN, "mono")
    footer(d); return im

@slide
def end():
    im = Image.new("RGB", (W, H), "#12161C"); d = ImageDraw.Draw(im)
    sz = 76
    while d.textbbox((112, 0), "WHAT MONEY MYTH", font=font(sz))[2] > 780: sz -= 2
    f = font(sz); y = 330
    for t, c in (("WHAT MONEY MYTH", "#F3F4F6"), ("SHOULD WE TEST", "#FACC15"), ("NEXT?", "#FACC15")):
        d.text((112, y), t, font=f, fill=c); y += int(sz * 1.26)
    d.text((112, y + 40), "DROP IT IN THE COMMENTS", font=font(34), fill="#F3F4F6")
    d.text((112, y + 100), "SIMULATION CODE LINKED BELOW", font=font(26, "reg"), fill="#94A3B8")
    d.text((112, H - 70), "MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE", font=font(20, "reg"), fill="#64748B")
    assert d.textbbox((112, 330), "WHAT MONEY MYTH", font=f)[2] <= 800
    return im

if __name__ == "__main__":
    for name, fn in slides.items():
        fn().save(os.path.join(OUT, f"{name}.png"))
    print("rendered", len(slides))
    print(dict(gap_pay=gap_pay, gap_wealth=gap_wealth, cum35=cum[9], cum65=cum[-1], careful=careful_gap, win=careful_win,
               early=early_gap, weak=weak, hot=hot, be=breakeven, half=half_pt, ls=losing_switch, lm=losing_mover))
