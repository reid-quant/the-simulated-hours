"""Code-drawn slides for 'The Exact Salary Where Money Stops Making You Happier'.
Renders D001-D024 and the Channel End Card at 1920x1080. Sim numbers come from sim.py (seed 2026).
Slides marked SKETCH draw the shape a study reported, not our data.
Usage: python3 slides.py <sim.py path> <out dir>
"""
import sys, os, io, contextlib, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SIM, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
CREAM, INK, CHAR = "#F3ECDC", "#141414", "#14181F"
GREEN, RED, GOLD, MUTED = "#1FA855", "#D92626", "#EAB308", "#8A8270"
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

# ---------------- model data ----------------
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(SIM).read(), ns)
cu, ca = ns["curve"](ns["UP"]), ns["curve"](ns["AN"])
U_pay = np.array([c[2] for c in cu]); U_h = np.array([c[3] for c in cu]); U_w = np.array([c[4] for c in cu])
A_pay = np.array([c[2] for c in ca]); A_h = np.array([c[3] for c in ca]); A_w = np.array([c[4] for c in ca])
BEND_A, BEND_U = ns["flat_point"](ns["AN"]), ns["flat_point"](ns["UP"])
h100 = np.interp(100_000, A_pay, A_h); need100 = np.interp(h100, U_h, U_pay)
UP_H, AN_H, UP_W, AN_W = ns["UP"][0], ns["AN"][0], ns["UP"][2], ns["AN"][2]
worry_up, worry_an = (UP_W[:, 9:] > 2).mean(), (AN_W[:, 9:] > 2).mean()
up_happier = (UP_H[:, 9:] > AN_H[:, 9:]).mean()
an_career = (AN_H.mean(1) > UP_H.mean(1)).mean()
yrs_up, yrs_an = np.median((UP_W > 2).sum(1)), np.median((AN_W > 2).sum(1))

def k(v): return f"${v/1e3:.0f}K"

# ---------------- helpers ----------------
def base(dark=False):
    im = Image.new("RGB", (W, H), CHAR if dark else CREAM)
    return im, ImageDraw.Draw(im)

def header(d, text, dark=False, y=70):
    d.text((W // 2, y), text, font=font(84), fill=CREAM if dark else INK, anchor="mt")

def sub(d, text, dark=False):
    d.text((W // 2, 205), text, font=font(32, "reg"), fill="#9AA3B2" if dark else MUTED, anchor="mm")

def footer(d, dark=False, text="MODEL · NOT FINANCIAL ADVICE"):
    d.text((W // 2, H - 48), text, font=font(24, "reg"), fill="#7C8594" if dark else MUTED, anchor="mb")

def ctext(d, xy, text, size, fill, kind="bold", anchor="mm"):
    d.text(xy, text, font=font(size, kind), fill=fill, anchor=anchor)

def person(d, cx, cy, s, color):
    r = s * 0.22
    d.ellipse([cx - r, cy - s * 0.5, cx + r, cy - s * 0.5 + 2 * r], fill=color)
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.02, cx + s * 0.32, cy + s * 0.5], radius=int(s * 0.18), fill=color)

def icon_grid(d, n, cols, highlight, box, color_hi, color_lo="#B9AF98"):
    x0, y0, x1, y1 = box
    rows = math.ceil(n / cols)
    s = min((x1 - x0) / cols, (y1 - y0) / rows)
    gx = x0 + ((x1 - x0) - s * cols) / 2; gy = y0 + ((y1 - y0) - s * rows) / 2
    for i in range(n):
        r, c = divmod(i, cols)
        person(d, gx + s * c + s / 2, gy + s * r + s / 2, s * 0.85, color_hi if i < highlight else color_lo)

BOX = (260, 270, 1640, 880)
XMAX, YMIN, YMAX = 460_000, 46, 63
def axes(d, dark=False, ylabel="HAPPINESS SCORE (0-100)", xt=(50e3, 100e3, 150e3, 200e3, 300e3, 400e3), yt=(50, 55, 60)):
    x0, y0, x1, y1 = BOX; ink = CREAM if dark else INK; grid = "#2A3240" if dark else GRID
    X = lambda v: x0 + (x1 - x0) * v / XMAX
    Y = lambda v: y1 - (y1 - y0) * (v - YMIN) / (YMAX - YMIN)
    for t in yt:
        d.line([x0, Y(t), x1, Y(t)], fill=grid, width=2)
        d.text((x0 - 18, Y(t)), f"{t}", font=font(26, "reg"), fill=ink, anchor="rm")
    d.line([x0, y1, x1, y1], fill=ink, width=4)
    for t in xt:
        d.text((X(t), y1 + 16), k(t), font=font(24, "reg"), fill=ink, anchor="mt")
    d.text((x0, y0 - 30), ylabel, font=font(22, "reg"), fill=ink, anchor="lm")
    d.text((x1, y1 + 56), "YEARLY PAY", font=font(22, "reg"), fill=ink, anchor="rm")
    return X, Y

def curve_line(d, X, Y, pay, h, col, label=None):
    p = [(X(a), Y(b)) for a, b in zip(pay, h)]
    d.line(p, fill=col, width=9, joint="curve")
    if label: d.text((p[-1][0] + 14, p[-1][1]), label, font=font(30), fill=col, anchor="lm")
    return p

def marker(d, X, Y, pay, h, x, col=GOLD, label=None, below=False):
    y = np.interp(x, pay, h); cx, cy = X(x), Y(y)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=col, width=7)
    if label:
        d.text((cx, cy + (60 if below else -60)), label, font=font(44), fill=col, anchor="mm")

def happiness_chart(d, which, dark=False, marks=True):
    X, Y = axes(d, dark)
    if "A" in which: curve_line(d, X, Y, A_pay, A_h, GREEN, "ANCHOR")
    if "U" in which: curve_line(d, X, Y, U_pay, U_h, RED, "UPGRADER")
    if marks and "A" in which: marker(d, X, Y, A_pay, A_h, BEND_A, GOLD, "≈ " + k(round(BEND_A, -4)))
    if marks and "U" in which: marker(d, X, Y, U_pay, U_h, BEND_U, GOLD, "≈ " + k(round(BEND_U, -4)), below=True)
    return X, Y

def sketch(d, pts_list, dark=False):
    x0, y0, x1, y1 = BOX; ink = CREAM if dark else INK
    d.line([x0, y1, x1, y1], fill=ink, width=4); d.line([x0, y0, x0, y1], fill=ink, width=4)
    d.text((x0, y0 - 30), "DAY-TO-DAY MOOD", font=font(22, "reg"), fill=ink, anchor="lm")
    d.text((x1, y1 + 30), "INCOME →", font=font(22, "reg"), fill=ink, anchor="rm")
    for pts, col, lab in pts_list:
        p = [(x0 + (x1 - x0) * a, y1 - (y1 - y0) * b) for a, b in pts]
        d.line(p, fill=col, width=10, joint="curve")
        if lab: d.text((p[-1][0] - 10, p[-1][1] - 40), lab, font=font(30), fill=col, anchor="rm")

def logcurve(a0, a1, b0, b1, bend=None, flat=None, accel=False, n=40):
    out = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        if bend is not None and a > bend: b = flat
        else:
            b = b0 + (b1 - b0) * math.log1p(9 * (a - a0) / (a1 - a0)) / math.log(10)
            if accel and a > 0.45: b += 0.5 * (a - 0.45) ** 1.6
        out.append((a, b))
    return out

slides = {}
def slide(fn):
    slides[fn.__name__.upper()] = fn; return fn

# ---------------- D slides ----------------
@slide
def d001():
    im, d = base(); header(d, "$75K"); sub(d, "THE FAMOUS ANSWER (2010)")
    x0, y0, x1, y1 = BOX
    pts = [(a, 0.15 + 0.6 * math.log1p(9 * a / 0.42) / math.log(10)) if a < 0.42 else (a, 0.75) for a in np.linspace(0, 1, 60)]
    sketch(d, [(pts, GOLD, "")])
    bx = x0 + (x1 - x0) * 0.42
    for yy in range(y0, y1, 26): d.line([bx, yy, bx, yy + 13], fill=GOLD, width=4)
    ctext(d, (bx, y1 + 40), "$75K", 34, GOLD)
    footer(d, text="SKETCH OF STUDY RESULT · KAHNEMAN & DEATON 2010"); return im

@slide
def d002():
    im, d = base(); header(d, "NO CEILING"); sub(d, "THE 2021 ANSWER")
    sketch(d, [(logcurve(0, 1, 0.1, 0.92), GREEN, "")])
    footer(d, text="SKETCH OF STUDY RESULT · KILLINGSWORTH 2021"); return im

@slide
def d003():
    im, d = base(); header(d, "20,000 CAREERS"); sub(d, "30 YEARS EACH")
    x0, y0, x1, y1 = 360, 290, 1560, 880; cols, rows = 200, 100
    rng = np.random.default_rng(1)
    for r in range(rows):
        for c in range(cols):
            x = x0 + (x1 - x0) * c / (cols - 1); y = y0 + (y1 - y0) * r / (rows - 1)
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=GREEN if rng.random() < 0.02 else "#B9AF98")
    footer(d); return im

@slide
def d004():
    im, d = base(); header(d, "EVERY CAREER, TWICE"); sub(d, "SAME PAY · SAME MARKETS · SAME BAD LUCK")
    for i, (lab, col) in enumerate((("UPGRADER", RED), ("ANCHOR", GREEN))):
        y = 470 + i * 260
        d.text((300, y), lab, font=font(44), fill=col, anchor="lm")
        d.line([680, y, 1640, y], fill=INK, width=5)
        for j in range(31):
            x = 680 + 960 * j / 30; d.line([x, y - 14, x, y + 14], fill=INK, width=3)
        for j in (4, 11, 19, 26):
            x = 680 + 960 * j / 30; d.rectangle([x - 18, y - 70, x + 18, y - 34], fill=GOLD)
        for j in (8, 21):
            x = 680 + 960 * j / 30; ctext(d, (x, y - 52), "×", 48, RED)
    ctext(d, (1160, 925), "■ RAISE      × BAD YEAR", 26, MUTED, "reg")
    footer(d); return im

@slide
def d005():
    im, d = base(); header(d, "THE BEND"); sub(d, "AVERAGE HAPPINESS BY PAY (YEARS 10-30)")
    happiness_chart(d, "A"); footer(d); return im

@slide
def d006():
    im, d = base(); header(d, "≈ " + k(round(BEND_U, -4))); sub(d, "THE UPGRADER'S BEND SLIDES AWAY")
    happiness_chart(d, "AU"); footer(d); return im

@slide
def d007():
    im, d = base(); header(d, "EVERY DOUBLING"); sub(d, "ANCHOR, PAY ON A DOUBLING SCALE")
    x0, y0, x1, y1 = BOX
    lo, hi = math.log2(25e3), math.log2(460e3)
    X = lambda v: x0 + (x1 - x0) * (math.log2(v) - lo) / (hi - lo)
    Y = lambda v: y1 - (y1 - y0) * (v - YMIN) / (YMAX - YMIN)
    for t in (50, 55, 60):
        d.line([x0, Y(t), x1, Y(t)], fill=GRID, width=2); d.text((x0 - 18, Y(t)), f"{t}", font=font(26, "reg"), fill=INK, anchor="rm")
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    for t in (25e3, 50e3, 100e3, 200e3, 400e3):
        d.line([X(t), y1, X(t), y1 + 12], fill=INK, width=3); d.text((X(t), y1 + 18), k(t), font=font(26, "reg"), fill=INK, anchor="mt")
    p = [(X(a), Y(b)) for a, b in zip(A_pay, A_h)]
    d.line(p, fill=GREEN, width=9, joint="curve")
    d.text((x0, y0 - 30), "HAPPINESS SCORE (0-100)", font=font(22, "reg"), fill=INK, anchor="lm")
    footer(d); return im

@slide
def d008():
    im, d = base(); header(d, "UNDER 0.1 POINT"); sub(d, "WHAT ONE MORE $10K ADDS, ANCHOR")
    mids = (A_pay[1:] + A_pay[:-1]) / 2
    gain = np.diff(A_h) / (np.diff(A_pay) / 1e4)
    x0, y0, x1, y1 = BOX; n = len(gain); bw = (x1 - x0) / n
    gmax = max(gain) * 1.1
    for i, (m, g) in enumerate(zip(mids, gain)):
        h = (y1 - y0) * g / gmax
        col = GREEN if g >= 0.1 else "#B9AF98"
        d.rectangle([x0 + i * bw + 8, y1 - h, x0 + (i + 1) * bw - 8, y1], fill=col)
        d.text((x0 + (i + .5) * bw, y1 + 16), k(round(m, -3)), font=font(20, "reg"), fill=INK, anchor="mt")
    yt = y1 - (y1 - y0) * 0.1 / gmax
    for xx in range(x0, x1, 30): d.line([xx, yt, xx + 16, yt], fill=GOLD, width=4)
    d.text((x1, yt - 24), "0.1 POINT", font=font(28), fill=GOLD, anchor="rm")
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    footer(d); return im

@slide
def d009():
    im, d = base(); header(d, "1 IN 3"); sub(d, "UPGRADER: YEARS WITH REAL MONEY STRESS")
    icon_grid(d, 3, 3, 1, (460, 330, 1460, 860), RED); footer(d)
    assert round(worry_up * 3) == 1, worry_up
    return im

@slide
def d010():
    im, d = base(); header(d, "1 IN 7"); sub(d, "ANCHOR: YEARS WITH REAL MONEY STRESS")
    icon_grid(d, 7, 7, 1, (260, 400, 1660, 800), RED, GREEN); footer(d)
    assert round(worry_an * 7) == 1, worry_an
    return im

@slide
def d011():
    im, d = base(); header(d, "GONE BY ≈ $90K"); sub(d, "AVERAGE MONEY-WORRY PENALTY BY PAY")
    x0, y0, x1, y1 = BOX; n = len(A_pay); bw = (x1 - x0) / n; wmax = 12.5
    for i in range(n):
        for j, (w, col) in enumerate(((U_w[i], RED), (A_w[i], GREEN))):
            h = (y1 - y0) * w / wmax; xa = x0 + i * bw + 8 + j * (bw - 16) / 2
            d.rectangle([xa, y1 - h, xa + (bw - 16) / 2 - 3, y1], fill=col)
        d.text((x0 + (i + .5) * bw, y1 + 16), k(round(A_pay[i], -3)), font=font(20, "reg"), fill=INK, anchor="mt")
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    d.text((x1, y0), "UPGRADER", font=font(30), fill=RED, anchor="rm"); d.text((x1, y0 + 44), "ANCHOR", font=font(30), fill=GREEN, anchor="rm")
    footer(d); return im

@slide
def d012():
    im, d = base(True); header(d, "THE $100K WALL", True); sub(d, "THE UNHAPPIEST GROUP", True)
    pts = [(a, 0.1 + 0.55 * math.log1p(9 * a / 0.45) / math.log(10)) if a < 0.45 else (a, 0.65) for a in np.linspace(0, 1, 60)]
    sketch(d, [(pts, GOLD, "")], dark=True)
    x0, y0, x1, y1 = BOX; bx = x0 + (x1 - x0) * 0.45
    for yy in range(y0, y1, 26): d.line([bx, yy, bx, yy + 13], fill=RED, width=4)
    ctext(d, (bx, y1 + 40), "$100K", 34, RED)
    footer(d, True, "SKETCH OF STUDY RESULT · KILLINGSWORTH, KAHNEMAN & MELLERS 2023"); return im

@slide
def d013():
    im, d = base(); header(d, "HALF FADES"); sub(d, "OUR ASSUMPTION: HOW A RAISE'S BOOST FADES")
    x0, y0, x1, y1 = BOX; th, sp = ns["THETA"], ns["HABIT_SPEED"]
    ts = np.linspace(0, 6, 61); v = 1 - th * (1 - (1 - sp) ** ts)
    X = lambda t: x0 + (x1 - x0) * t / 6; Y = lambda b: y1 - (y1 - y0) * b
    for t in range(7): d.text((X(t), y1 + 16), f"YR {t}", font=font(24, "reg"), fill=INK, anchor="mt")
    for b, lab in ((1, "100%"), (0.5, "50%")):
        d.line([x0, Y(b), x1, Y(b)], fill=GRID, width=2); d.text((x0 - 18, Y(b)), lab, font=font(26, "reg"), fill=INK, anchor="rm")
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    d.line([(X(t), Y(b)) for t, b in zip(ts, v)], fill=GOLD, width=9, joint="curve")
    footer(d); return im

def worlds(d, show_b):
    groups = [("WORLD A", 50e3, 25e3)] + ([("WORLD B", 100e3, 200e3)] if show_b else [])
    x0, y1, top = 360, 860, 330; vmax = 210e3
    for g, (lab, you, oth) in enumerate(groups):
        gx = x0 + g * 640
        for j, (v, col, nm) in enumerate(((you, GREEN, "YOU"), (oth, "#B9AF98", "EVERYONE ELSE"))):
            bx = gx + j * 230; h = (y1 - top) * v / vmax
            d.rectangle([bx, y1 - h, bx + 170, y1], fill=col)
            ctext(d, (bx + 85, y1 - h - 34), k(v), 40, INK)
            ctext(d, (bx + 85, y1 + 30), nm, 22, INK, "reg")
        ctext(d, (gx + 200, 270), lab, 40, INK)
    d.line([300, y1, 1660, y1], fill=INK, width=4)

@slide
def d014():
    im, d = base(); header(d, "WOULD YOU RATHER"); worlds(d, False)
    footer(d, text="SOLNICK & HEMENWAY 1998"); return im

@slide
def d015():
    im, d = base(); header(d, "WOULD YOU RATHER"); worlds(d, True)
    footer(d, text="SOLNICK & HEMENWAY 1998"); return im

@slide
def d016():
    im, d = base(); header(d, "$100K = $200K"); sub(d, "SAME HAPPINESS, TWICE THE PAY")
    X, Y = axes(d)
    curve_line(d, X, Y, A_pay, A_h, GREEN, "ANCHOR"); curve_line(d, X, Y, U_pay, U_h, RED, "UPGRADER")
    for xx in range(int(X(100e3)), int(X(need100)), 30): d.line([xx, Y(h100), xx + 16, Y(h100)], fill=GOLD, width=5)
    for x, col in ((100e3, GREEN), (need100, RED)):
        d.ellipse([X(x) - 18, Y(h100) - 18, X(x) + 18, Y(h100) + 18], fill=col)
        d.text((X(x), Y(h100) + 52), k(round(x, -4)), font=font(38), fill=col, anchor="mm")
    footer(d); return im

@slide
def d017():
    im, d = base(); header(d, "6 IN 10"); sub(d, "YEARS THE UPGRADER FEELS A LITTLE HAPPIER")
    icon_grid(d, 10, 10, 6, (220, 420, 1700, 780), RED, GREEN); footer(d)
    assert round(up_happier * 10) == 6, up_happier
    return im

@slide
def d018():
    im, d = base(True); header(d, f"{yrs_up:.0f} vs {yrs_an:.0f} YEARS", True); sub(d, "STRESSED YEARS IN A 30-YEAR CAREER (MEDIAN)", True)
    for i, (lab, n, col) in enumerate((("UPGRADER", int(yrs_up), RED), ("ANCHOR", int(yrs_an), GREEN))):
        y = 470 + i * 240
        d.text((260, y), lab, font=font(40), fill=col, anchor="lm")
        idx = set(np.linspace(2, 27, n).astype(int))
        for j in range(30):
            x = 640 + j * 36
            d.rounded_rectangle([x, y - 40, x + 28, y + 40], radius=6, fill=col if j in idx else "#3A4250")
    footer(d, True); return im

@slide
def d019():
    im, d = base(); header(d, "2 IN 3"); sub(d, "CAREERS WHERE THE ANCHOR IS HAPPIER OVERALL")
    icon_grid(d, 3, 3, 2, (460, 330, 1460, 860), GREEN, RED); footer(d)
    assert round(an_career * 3) == 2, an_career
    return im

@slide
def d020():
    im, d = base(); header(d, "THREE BOXES")
    for i, t in enumerate(("BILLS COVERED", "SOMETHING INVESTED EVERY MONTH", "6 MONTHS OF COSTS IN CASH")):
        y = 380 + i * 170
        d.rounded_rectangle([420, y - 50, 520, y + 50], radius=14, outline=INK, width=7)
        d.line([440, y, 465, y + 28, 505, y - 34], fill=GREEN, width=12)
        d.text((580, y), t, font=font(52), fill=INK, anchor="lm")
    footer(d); return im

@slide
def d021():
    im, d = base(); header(d, "HAPPY vs UNHAPPY"); sub(d, "PAST $100K, THE GROUPS SPLIT")
    unhappy = [(a, 0.05 + 0.4 * math.log1p(9 * a / 0.45) / math.log(10)) if a < 0.45 else (a, 0.45) for a in np.linspace(0, 1, 60)]
    happy = [(a, 0.45 + 0.3 * math.log1p(9 * a) / math.log(10) + (0.35 * (a - 0.45) ** 1.5 if a > 0.45 else 0)) for a in np.linspace(0, 1, 60)]
    sketch(d, [(happy, GREEN, "HAPPIEST"), (unhappy, RED, "UNHAPPIEST")])
    x0, y0, x1, y1 = BOX; bx = x0 + (x1 - x0) * 0.45
    for yy in range(y0, y1, 26): d.line([bx, yy, bx, yy + 13], fill=GOLD, width=4)
    ctext(d, (bx, y1 + 40), "$100K", 34, GOLD)
    footer(d, text="SKETCH OF STUDY RESULT · KILLINGSWORTH, KAHNEMAN & MELLERS 2023"); return im

@slide
def d022():
    im, d = base(True); header(d, "≈ " + k(round(BEND_A, -4)), True); sub(d, "HOLD YOUR LIFESTYLE STEADY", True)
    happiness_chart(d, "A", dark=True); footer(d, True); return im

@slide
def d023():
    im, d = base(True); header(d, "≈ " + k(round(BEND_U, -4)), True); sub(d, "KEEP UPGRADING", True)
    happiness_chart(d, "AU", dark=True); footer(d, True); return im

@slide
def d024():
    im, d = base(True); header(d, "CODE BELOW", True)
    ctext(d, (W // 2, 470), "RUN 12 DEC 2026 · SEED 2026", 48, GOLD, "mono")
    ctext(d, (W // 2, 580), "github.com/reid-quant/the-simulated-hours", 46, CREAM, "mono")
    footer(d, True); return im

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
    assert d.textbbox((112, 330), "WHAT MONEY MYTH", font=f)[2] <= 800, "end card text crosses x=800"
    return im

if __name__ == "__main__":
    for name, fn in slides.items():
        fn().save(os.path.join(OUT, f"{name}.png"))
    print("rendered", len(slides), "| bend A", BEND_A, "U", BEND_U, "| upgrader match for $100k", round(need100, -3),
          "| worry", round(worry_up, 3), round(worry_an, 3), "| up happier", round(up_happier, 3), "| anchor career", round(an_career, 3),
          "| stressed yrs", yrs_up, yrs_an)
