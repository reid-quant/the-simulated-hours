"""Code-drawn slides for 'Psychology of People Who Quietly Get Rich'.
Renders D001-D022 and the Channel End Card at 1920x1080 from sim.py (fixed seed).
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

# ---------------- model data (all numbers from sim.py) ----------------
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(SIM).read(), ns)
A_med = np.median(ns["A_path"], 0)
B_med = np.median(ns["B_path"], 0)
Bfee_med = np.median(ns["B_fee_path"], 0)

def save_rate_path(start_income, save_rate, creep, fee, raise_boost=0.0):
    N, Y = ns["N"], ns["YEARS"]
    income = np.full(N, start_income, float); spend = income * (1 - save_rate); out = []
    for t in range(Y):
        out.append(np.median(1 - spend / income))
        growth = ns["raise_shock"][:, t] + raise_boost + np.where(ns["promo"][:, t], ns["PROMO_SIZE"], 0.0)
        new = income * (1 + growth); r = new - income
        spend = spend + np.where(r > 0, creep * r, (1 - save_rate) * r); income = new
    out.append(np.median(1 - spend / income))
    return np.array(out) * 100
A_sr = save_rate_path(95_000, 0.15, 0.90, 0.010, 0.005)
B_sr = save_rate_path(60_000, 0.20, 0.50, 0.0005)

def money(v):
    return f"${v/1e6:.2f}M" if abs(v) >= 1e6 else f"${v/1e3:.0f}K"

# ---------------- helpers ----------------
def base(dark=False):
    im = Image.new("RGB", (W, H), CHAR if dark else CREAM)
    return im, ImageDraw.Draw(im)

def header(d, text, dark=False, y=70):
    f = font(84)
    d.text((W // 2, y), text, font=f, fill=CREAM if dark else INK, anchor="mt")

def footer(d, dark=False):
    d.text((W // 2, H - 48), "MODEL · NOT FINANCIAL ADVICE", font=font(24, "reg"),
           fill="#7C8594" if dark else MUTED, anchor="mb")

def ctext(d, xy, text, size, fill, kind="bold", anchor="mm"):
    d.text(xy, text, font=font(size, kind), fill=fill, anchor=anchor)

def person(d, cx, cy, s, color):
    """Simple figure icon: round head + rounded body."""
    r = s * 0.22
    d.ellipse([cx - r, cy - s * 0.5, cx + r, cy - s * 0.5 + 2 * r], fill=color)
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.02, cx + s * 0.32, cy + s * 0.5], radius=int(s * 0.18), fill=color)

def icon_grid(d, n, cols, highlight, box, color_hi, color_lo="#B9AF98", size=None):
    x0, y0, x1, y1 = box
    rows = math.ceil(n / cols)
    s = size or min((x1 - x0) / cols, (y1 - y0) / rows)
    gx = x0 + ((x1 - x0) - s * cols) / 2; gy = y0 + ((y1 - y0) - s * rows) / 2
    for i in range(n):
        r, c = divmod(i, cols)
        person(d, gx + s * c + s / 2, gy + s * r + s / 2, s * 0.85, color_hi if i < highlight else color_lo)

def chart(d, box, series, ymax, xlabels=True, ylab=money, yticks=None, dark=False):
    x0, y0, x1, y1 = box
    ink = CREAM if dark else INK
    grid = "#2A3240" if dark else GRID
    n = len(series[0][0])
    X = lambda i: x0 + (x1 - x0) * i / (n - 1)
    Y = lambda v: y1 - (y1 - y0) * v / ymax
    for t in (yticks or np.linspace(0, ymax, 5)[1:]):
        d.line([x0, Y(t), x1, Y(t)], fill=grid, width=2)
        d.text((x0 - 18, Y(t)), ylab(t), font=font(26, "reg"), fill=ink, anchor="rm")
    d.line([x0, y1, x1, y1], fill=ink, width=4)
    if xlabels:
        for yr in (0, 5, 10, 15, 20, 25, 30):
            i = yr * (n - 1) / 30
            d.text((X(i), y1 + 16), f"YR {yr}", font=font(24, "reg"), fill=ink, anchor="mt")
    pts = []
    for vals, col, wd in series:
        p = [(X(i), Y(v)) for i, v in enumerate(vals)]
        d.line(p, fill=col, width=wd, joint="curve"); pts.append(p)
    return X, Y, pts

def with0(a):
    return np.concatenate([[0.0], a])

slides = {}
def slide(fn):
    slides[fn.__name__.upper()] = fn; return fn

# ---------------- D slides ----------------
@slide
def d001():
    im, d = base(); header(d, "20,000 CAREERS")
    x0, y0, cw, ch = 260, 230, 1400, 700
    rng = np.random.default_rng(7); hi = set(rng.choice(20000, 60, replace=False))
    for i in range(20000):
        r, c = divmod(i, 200); x = x0 + c * cw / 200; y = y0 + r * ch / 100
        d.rectangle([x, y, x + 3, y + 3], fill=GREEN if i in hi else "#A89F88")
    footer(d); return im

@slide
def d002():
    im, d = base(); header(d, "30 YEARS")
    x0, x1, y = 200, 1720, 560
    d.line([x0, y, x1, y], fill=INK, width=6)
    for k in range(31):
        x = x0 + (x1 - x0) * k / 30; big = k % 5 == 0
        d.line([x, y - (40 if big else 22), x, y + (40 if big else 22)], fill=INK, width=5 if big else 3)
    ctext(d, (x0, y + 90), "AGE 25", 44, INK); ctext(d, (x1, y + 90), "AGE 55", 44, INK)
    footer(d); return im

def bars(d, items, vmax, box, labels_below=True, outline_only=False):
    x0, y0, x1, y1 = box; n = len(items); bw = 300; gap = (x1 - x0 - n * bw) / (n + 1)
    for k, (lab, val, col, show) in enumerate(items):
        bx = x0 + gap + k * (bw + gap); top = y1 - (y1 - y0) * val / vmax
        if outline_only or not show:
            d.rectangle([bx, top, bx + bw, y1], outline=col, width=8)
        else:
            d.rectangle([bx, top, bx + bw, y1], fill=col)
        if show:
            ctext(d, (bx + bw / 2, top - 50), money(val), 72, col)
        ctext(d, (bx + bw / 2, y1 + 50), lab, 40, INK)
    d.line([x0, y1, x1, y1], fill=INK, width=5)

A_pay, B_pay = 4_230_000, 2_460_000
A_end, B_end = 670_000, 1_230_000

@slide
def d003():
    im, d = base(); header(d, "+$1.7M EARNED")
    bars(d, [("SPENDER", A_pay, RED, True), ("BUILDER", B_pay, GREEN, True)], 4.6e6, (460, 300, 1460, 880))
    ctext(d, (W // 2, 205), "LIFETIME PAY, 30 YEARS (MEDIAN)", 32, MUTED, "reg")
    footer(d); return im

@slide
def d004():
    im, d = base(); header(d, "HALF THE WEALTH")
    ctext(d, (W // 2, 205), "WEALTH AT YEAR 30 (MEDIAN)", 32, MUTED, "reg")
    bars(d, [("SPENDER", 1.4e6, RED, False), ("BUILDER", 1.4e6, GREEN, False)], 1.45e6, (460, 300, 1460, 880))
    footer(d); return im

@slide
def d005():
    im, d = base(); header(d, "$670K vs $1.23M")
    ctext(d, (W // 2, 205), "WEALTH AT YEAR 30 (MEDIAN)", 32, MUTED, "reg")
    bars(d, [("SPENDER", A_end, RED, True), ("BUILDER", B_end, GREEN, True)], 1.45e6, (460, 300, 1460, 880))
    footer(d); return im

@slide
def d006():
    im, d = base(); header(d, "2 IN 3")
    ctext(d, (W // 2, 205), "AT YEAR 5, THE SPENDER IS AHEAD", 32, MUTED, "reg")
    icon_grid(d, 3, 3, 2, (460, 330, 1460, 860), RED, GREEN)
    footer(d); return im

def wealth_chart(d, title, shade=False, dark=False, circle=True):
    header(d, title, dark)
    box = (250, 260, 1700, 880)
    a, b = with0(A_med), with0(B_med)
    X, Y, (pa, pb) = chart(d, box, [(a, RED, 8), (b, GREEN, 8)], 1.4e6,
                           yticks=[350e3, 700e3, 1.05e6, 1.4e6], dark=dark)
    if shade:
        cross = int(np.argmax(b > a))
        poly = [pb[i] for i in range(cross, 31)] + [pa[i] for i in range(30, cross - 1, -1)]
        d.polygon(poly, fill="#1E5A3A" if dark else "#BFE3C9")
        d.line(pa, fill=RED, width=8, joint="curve"); d.line(pb, fill=GREEN, width=8, joint="curve")
    else:
        cross = int(np.argmax(b > a))
    if circle:
        cx, cy = X(7), Y((a[7] + b[7]) / 2)
        d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], outline=GOLD, width=7)
    ink = CREAM if dark else INK
    d.text((pa[-1][0] + 14, pa[-1][1]), "SPENDER", font=font(30), fill=RED, anchor="lm")
    d.text((pb[-1][0] + 14, pb[-1][1]), "BUILDER", font=font(30), fill=GREEN, anchor="lm")
    return X, Y, a, b

@slide
def d007():
    im, d = base(True); wealth_chart(d, "YEAR 7", dark=True); footer(d, True); return im

@slide
def d008():
    im, d = base(True); wealth_chart(d, "THE GAP", shade=True, dark=True, circle=False); footer(d, True); return im

def sr_chart(d, title, both):
    header(d, title)
    ctext(d, (W // 2, 205), "SHARE OF INCOME SAVED EACH YEAR (MEDIAN)", 32, MUTED, "reg")
    s = [(A_sr, RED, 8)] + ([(B_sr, GREEN, 8)] if both else [])
    X, Y, pts = chart(d, (250, 280, 1700, 880), s, 45, ylab=lambda v: f"{v:.0f}%", yticks=[10, 20, 30, 40])
    d.text((pts[0][-1][0] + 14, pts[0][-1][1]), f"{A_sr[-1]:.1f}%", font=font(40), fill=RED, anchor="lm")
    if both:
        d.text((pts[1][-1][0] + 14, pts[1][-1][1]), f"{B_sr[-1]:.1f}%", font=font(40), fill=GREEN, anchor="lm")

@slide
def d009():
    im, d = base(); sr_chart(d, "UNDER 12%", False); footer(d); return im

@slide
def d010():
    im, d = base(); sr_chart(d, "NEARLY 40%", True); footer(d); return im

@slide
def d011():
    im, d = base(); header(d, "37% TO 86%")
    ctext(d, (W // 2, 205), "NEW EMPLOYEES ENROLLED IN THE 401(K)", 32, MUTED, "reg")
    icon_grid(d, 100, 10, 37, (180, 290, 900, 860), GREEN)
    icon_grid(d, 100, 10, 86, (1020, 290, 1740, 860), GREEN)
    ctext(d, (540, 920), "OPT IN", 40, INK); ctext(d, (1380, 920), "AUTOMATIC", 40, INK)
    footer(d); return im

@slide
def d012():
    im, d = base(); header(d, "3.5% TO 13.6%")
    ctext(d, (W // 2, 205), "AVERAGE SAVINGS RATE ACROSS FOUR RAISES", 32, MUTED, "reg")
    vals = [3.5, 6.5, 9.4, 11.6, 13.6]; labs = ["START", "RAISE 1", "RAISE 2", "RAISE 3", "RAISE 4"]
    x0, x1, y0, y1 = 260, 1660, 300, 860; bw = 200; gap = (x1 - x0 - 5 * bw) / 6
    for k, v in enumerate(vals):
        bx = x0 + gap + k * (bw + gap); top = y1 - (y1 - y0) * v / 15
        d.rectangle([bx, top, bx + bw, y1], fill=GREEN if k else "#B9AF98")
        ctext(d, (bx + bw / 2, top - 36), f"{v}%", 46, INK); ctext(d, (bx + bw / 2, y1 + 40), labs[k], 32, INK)
    d.line([x0, y1, x1, y1], fill=INK, width=5)
    footer(d); return im

def fee_chart(d, title, mark):
    header(d, title)
    ctext(d, (W // 2, 205), "THE QUIET BUILDER'S CAREER, RUN TWICE (MEDIAN WEALTH)", 32, MUTED, "reg")
    b, f = with0(B_med), with0(Bfee_med)
    X, Y, (pb, pf) = chart(d, (250, 280, 1650, 880), [(b, GREEN, 8), (f, RED, 8)], 1.4e6,
                           yticks=[350e3, 700e3, 1.05e6, 1.4e6])
    off = 90 if mark else 14
    d.text((pb[-1][0] + off, pb[-1][1] - 22), "0.05% FEE", font=font(30), fill=GREEN, anchor="lm")
    d.text((pf[-1][0] + off, pf[-1][1] + 22), "1% FEE", font=font(30), fill=RED, anchor="lm")
    if mark:
        x = pb[-1][0]; ya, yb = pb[-1][1], pf[-1][1]
        d.ellipse([x - 70, ya - 40, x + 70, yb + 40], outline=RED, width=7)

@slide
def d013():
    im, d = base(); fee_chart(d, "SAME LIFE, 1% FEE", False); footer(d); return im

@slide
def d014():
    im, d = base(); header(d, "$150,000")
    fee_chart(d, "", True)
    footer(d); return im

@slide
def d015():
    im, d = base(); header(d, "1 YEAR IN 25")
    ctext(d, (W // 2, 205), "A YEAR WITH NO INCOME AT ALL", 32, MUTED, "reg")
    x0, y0, s = 300, 340, 264
    for i in range(25):
        r, c = divmod(i, 5); x = x0 + c * s; y = y0 + r * 110
        col = RED if i == 17 else "#B9AF98"
        d.rounded_rectangle([x, y, x + s - 40, y + 86], radius=10, outline=col, width=6, fill=None if i != 17 else "#F6C9C9")
        d.rectangle([x, y, x + s - 40, y + 22], fill=col)
    footer(d); return im

def debt_grid(d, both):
    ctext(d, (W // 2, 205), "CAREERS THAT FELL INTO DEBT AT SOME POINT", 32, MUTED, "reg")
    icon_grid(d, 5, 5, 1, (160, 380, 860, 700), RED, "#B9AF98")
    ctext(d, (510, 800), "SPENDER: 1 IN 5", 44, INK)
    if both:
        icon_grid(d, 8, 8, 1, (980, 400, 1780, 680), RED, "#B9AF98")
        ctext(d, (1380, 800), "BUILDER: 1 IN 8", 44, INK)

@slide
def d016():
    im, d = base(); header(d, "1 IN 5 vs 1 IN 8"); debt_grid(d, False); footer(d); return im

@slide
def d017():
    im, d = base(); header(d, "1 IN 8"); debt_grid(d, True); footer(d); return im

@slide
def d018():
    im, d = base(); header(d, "20,000 OF 20,000")
    x0, y0, cw, ch = 260, 230, 1400, 700
    for i in range(20000):
        r, c = divmod(i, 200); x = x0 + c * cw / 200; y = y0 + r * ch / 100
        d.rectangle([x, y, x + 3, y + 3], fill=GREEN)
    footer(d); return im

@slide
def d019():
    im, d = base(); header(d, "3 IN 4")
    ctext(d, (W // 2, 205), "BUILDER STILL RICHER, EVEN WITH DIFFERENT LUCK", 32, MUTED, "reg")
    icon_grid(d, 4, 4, 3, (360, 340, 1560, 860), GREEN, RED)
    footer(d); return im

@slide
def d020():
    im, d = base(); header(d, "THE SYSTEM")
    items = ["HALF OF EVERY RAISE", "MONEY MOVED ON PAYDAY", "FEES NEAR ZERO", "A CUSHION FOR THE BAD YEAR"]
    for k, t in enumerate(items):
        y = 300 + k * 150
        d.rounded_rectangle([520, y, 600, y + 80], radius=12, outline=INK, width=6)
        d.line([(538, y + 42), (556, y + 62), (586, y + 18)], fill=GREEN, width=10)
        d.text((650, y + 40), t, font=font(54), fill=INK, anchor="lm")
    footer(d); return im

@slide
def d021():
    im, d = base(True); wealth_chart(d, "$670K vs $1.23M", shade=True, dark=True, circle=False); footer(d, True); return im

@slide
def d022():
    im, d = base(); header(d, "CODE BELOW")
    ctext(d, (W // 2, 430), "RUN 11 DEC 2026 · SEED 2026 · 20,000 CAREERS", 44, INK, "mono")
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
    assert d.textbbox((112, 330), "WHAT MONEY MYTH", font=f)[2] <= 800, "end card text crosses x=800"
    return im

if __name__ == "__main__":
    for name, fn in slides.items():
        fn().save(os.path.join(OUT, f"{name}.png"))
    print("rendered", len(slides), "| A_sr end", round(A_sr[-1], 1), "B_sr end", round(B_sr[-1], 1),
          "| cross yr", int(np.argmax(with0(B_med) > with0(A_med))))
