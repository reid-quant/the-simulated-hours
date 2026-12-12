"""Code-drawn slides for '7 Psychological Pricing Tricks Quietly Draining You'.
Renders D001-D025 and the Channel End Card at 1920x1080 from sim.py (fixed seed).
Study slides use figures from the cited papers (see README.md).
Usage: python3 slides.py <sim.py path> <out dir>
"""
import sys, os, io, contextlib, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SIM, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
CREAM, INK, CHAR = "#F3ECDC", "#141414", "#14181F"
GREEN, RED, GOLD, MUTED, FADE = "#1FA855", "#D92626", "#EAB308", "#8A8270", "#B9AF98"
GRID = "#D9CFB8"

def font(size, kind="bold"):
    c = {"bold": ["/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf",
                  "/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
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
N, YEARS = ns["N"], ns["YEARS"]
yearly, total_yearly, market = ns["yearly"], ns["total_yearly"], ns["market"]
MONTH = float(np.median(total_yearly)) / 12
TOTAL = float(np.median(ns["total_cost"]))
WON = float(np.median(ns["saved_by_rules"]))
OVER100 = float((ns["total_cost"] > 100_000).mean())
TRICK = [float(np.median(yearly[:, i] * ns["grow"])) for i in range(7)]
# script order: nine, anchor, decoy, free, drip, subscriptions, pay-later
ORDER = [0, 1, 2, 4, 5, 6, 3]
TV = [TRICK[i] for i in ORDER]
TL = ["ENDS IN 9", "FAKE 'WAS'", "DECOY", "'FREE'", "HIDDEN FEES", "GHOST SUBS", "TAP TO PAY"]
w = np.zeros(N); path = [np.zeros(N)]
for t in range(YEARS):
    w = (w + total_yearly) * (1 + market[:, t]); path.append(w.copy())
PATH = np.median(np.array(path), 1)
RAW = np.median(total_yearly) * np.arange(YEARS + 1)

def k(v): return f"${round(v, -3) / 1000:.0f},000"
def k10(v): return f"${round(v, -4) / 1000:.0f},000"
def kk(v): return f"${v / 1000:.0f}K"

# ---------------- helpers ----------------
def base(dark=False):
    im = Image.new("RGB", (W, H), CHAR if dark else CREAM)
    return im, ImageDraw.Draw(im)
def header(d, text, dark=False, y=70, size=84):
    d.text((W // 2, y), text, font=font(size), fill=CREAM if dark else INK, anchor="mt")
def footer(d, dark=False, text="MODEL · NOT FINANCIAL ADVICE"):
    d.text((W // 2, H - 48), text, font=font(24, "reg"), fill="#7C8594" if dark else MUTED, anchor="mb")
def ctext(d, xy, text, size, fill, kind="bold", anchor="mm"):
    d.text(xy, text, font=font(size, kind), fill=fill, anchor=anchor)
def person(d, cx, cy, s, color):
    r = s * 0.22
    d.ellipse([cx - r, cy - s * 0.5, cx + r, cy - s * 0.5 + 2 * r], fill=color)
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.02, cx + s * 0.32, cy + s * 0.5], radius=int(s * 0.18), fill=color)
def bars(d, items, vmax, box, bw=300, size=72, lab=44):
    """items: (label, value, color, value_text)"""
    x0, y0, x1, y1 = box; n = len(items); gap = (x1 - x0 - n * bw) / (n + 1)
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    for i, (label, val, col, txt) in enumerate(items):
        bx = x0 + gap + i * (bw + gap); top = y1 - (y1 - y0) * val / vmax
        d.rectangle([bx, top, bx + bw, y1], fill=col)
        if txt: ctext(d, (bx + bw / 2, top - 50), txt, size, col)
        ctext(d, (bx + bw / 2, y1 + 48), label, lab, INK)
def growth(d, upto_raw=True, show_inv=True, shade=False, dark=False):
    x0, y0, x1, y1 = 260, 260, 1660, 900; ymax = 200_000
    ink = CREAM if dark else INK
    X = lambda i: x0 + (x1 - x0) * i / YEARS
    Y = lambda v: y1 - (y1 - y0) * v / ymax
    for t in (50_000, 100_000, 150_000, 200_000):
        d.line([x0, Y(t), x1, Y(t)], fill="#2A3240" if dark else GRID, width=2)
        d.text((x0 - 18, Y(t)), kk(t), font=font(26, "reg"), fill=ink, anchor="rm")
    d.line([x0, y1, x1, y1], fill=ink, width=4)
    for yr in range(0, 31, 5):
        d.text((X(yr), y1 + 16), f"YR {yr}", font=font(24, "reg"), fill=ink, anchor="mt")
    if shade:
        poly = [(X(i), Y(PATH[i])) for i in range(YEARS + 1)] + [(X(i), Y(RAW[i])) for i in range(YEARS, -1, -1)]
        d.polygon(poly, fill="#F1C9C0" if not dark else "#4A1F1F")
    d.line([(X(i), Y(RAW[i])) for i in range(YEARS + 1)], fill=MUTED, width=6, joint="curve")
    ctext(d, (X(30) + 14, Y(RAW[-1])), "SPENT", 30, MUTED, anchor="lm")
    if show_inv:
        d.line([(X(i), Y(PATH[i])) for i in range(YEARS + 1)], fill=RED, width=9, joint="curve")
    return X, Y

slides = {}
def slide(fn):
    slides[fn.__name__.upper()] = fn; return fn

@slide
def d001():
    im, d = base(); header(d, "20,000 SHOPPERS")
    x0, y0, cw, ch = 260, 230, 1400, 700
    rng = np.random.default_rng(7); hi = set(rng.choice(20000, 60, replace=False))
    for i in range(20000):
        r, c = divmod(i, 200); x = x0 + c * cw / 200; y = y0 + r * ch / 100
        d.rectangle([x, y, x + 3, y + 3], fill=RED if i in hi else "#A89F88")
    footer(d); return im

@slide
def d002():
    im, d = base(); header(d, "30 YEARS")
    x0, x1, y = 200, 1720, 560
    d.line([x0, y, x1, y], fill=INK, width=6)
    for i in range(31):
        x = x0 + (x1 - x0) * i / 30; big = i % 5 == 0
        d.line([x, y - (40 if big else 22), x, y + (40 if big else 22)], fill=INK, width=5 if big else 3)
    ctext(d, (x0, y + 90), "YEAR 1", 44, INK); ctext(d, (x1, y + 90), "YEAR 30", 44, INK)
    ctext(d, (W // 2, y - 130), "NORMAL, EVERYDAY SHOPPING", 44, MUTED)
    footer(d); return im

def month_slide(sub):
    im, d = base(); header(d, "THE QUIET LEAK")
    ctext(d, (W // 2, 520), f"${round(MONTH, -1):.0f}", 300, RED)
    ctext(d, (W // 2, 760), sub, 60, INK)
    footer(d); return im
@slide
def d003(): return month_slide("A MONTH · TYPICAL SHOPPER")

@slide
def d004():
    im, d = base(); header(d, "INVESTED INSTEAD")
    growth(d, show_inv=False)
    ctext(d, (W // 2, 200), f"${round(MONTH, -1):.0f} A MONTH, FOR 30 YEARS", 40, MUTED)
    footer(d); return im

def total_slide(shade):
    im, d = base(); header(d, k10(TOTAL))
    X, Y = growth(d, shade=shade)
    ex, ey = X(30), Y(PATH[-1])
    d.ellipse([ex - 34, ey - 34, ex + 34, ey + 34], outline=RED, width=8)
    ctext(d, (ex - 60, ey - 10), "IF INVESTED", 34, RED, anchor="rm")
    ctext(d, (W // 2, 200), "WHAT THE LEAK COULD HAVE GROWN INTO", 40, MUTED)
    footer(d); return im
@slide
def d005(): return total_slide(False)

def trick_bars(reveal, focus, title, dark=False, tease=False):
    im, d = base(dark); header(d, title, dark)
    ink = CREAM if dark else INK
    x0, y0, x1, y1 = 180, 330, 1740, 880; bw = 170; n = 7; gap = (x1 - x0 - n * bw) / (n + 1); vmax = 50_000
    d.line([x0, y1, x1, y1], fill=ink, width=4)
    for i in range(7):
        bx = x0 + gap + i * (bw + gap); top = y1 - (y1 - y0) * TV[i] / vmax
        if tease:
            if i == focus:
                d.rectangle([bx, top, bx + bw, y1], fill=RED); ctext(d, (bx + bw / 2, top - 44), kk(TV[i]), 60, RED)
            else:
                d.rectangle([bx, y1 - 60, bx + bw, y1], outline="#4B5563", width=5); ctext(d, (bx + bw / 2, y1 - 110), "?", 60, "#6B7280")
            ctext(d, (bx + bw / 2, y1 + 44), f"TRICK {i + 1}", 30, ink)
            continue
        if i < reveal:
            col = RED if i == focus else FADE
            d.rectangle([bx, top, bx + bw, y1], fill=col)
            ctext(d, (bx + bw / 2, top - 40), kk(TV[i]), 60 if i == focus else 40, col if i == focus else MUTED)
        else:
            d.rectangle([bx, y1 - 40, bx + bw, y1], outline=FADE, width=4)
        ctext(d, (bx + bw / 2, y1 + 40), f"{i + 1}", 36, ink)
        ctext(d, (bx + bw / 2, y1 + 84), TL[i], 24, ink if i < reveal else FADE)
    ctext(d, (W // 2, 210), "COST OVER 30 YEARS, IF INVESTED INSTEAD · TYPICAL SHOPPER", 32, "#7C8594" if dark else MUTED)
    footer(d, dark); return im
@slide
def d006(): return trick_bars(0, 6, "TRICK 7", dark=True, tease=True)
@slide
def d007(): return trick_bars(1, 0, k(TV[0]))
@slide
def d009(): return trick_bars(2, 1, k(TV[1]))
@slide
def d012(): return trick_bars(3, 2, k(TV[2]))
@slide
def d013(): return trick_bars(4, 3, k(TV[3]))
@slide
def d015(): return trick_bars(5, 4, k(TV[4]))
@slide
def d018(): return trick_bars(6, 5, k(TV[5]))
@slide
def d020(): return trick_bars(7, 6, k(TV[6]))

@slide
def d008():
    im, d = base(); header(d, "2–3× MORE")
    bars(d, [("LOW DIGITS", 16, FADE, "$16"), ("HIGH DIGITS", 56, RED, "$56")], 70, (460, 330, 1460, 860))
    ctext(d, (W // 2, 220), "AVERAGE BID FOR THE SAME KEYBOARD", 40, MUTED)
    footer(d, text="ARIELY, LOEWENSTEIN & PRELEC 2003 · LOWEST VS HIGHEST FIFTH OF DIGITS"); return im

def decoy(with_decoy):
    im, d = base(); header(d, "WITH THE DECOY" if with_decoy else "WITHOUT IT")
    if with_decoy:
        items = [("WEB $59", 16, FADE, "16%"), ("PRINT $125", 0.6, GOLD, "0%"), ("PRINT + WEB $125", 84, RED, "84%")]
    else:
        items = [("WEB $59", 68, GREEN, "68%"), ("PRINT + WEB $125", 32, FADE, "32%")]
    bars(d, items, 100, (300, 330, 1620, 860), bw=330, lab=38)
    ctext(d, (W // 2, 220), "WHICH PLAN STUDENTS PICKED", 40, MUTED)
    footer(d, text="ARIELY 2008 · CLASSROOM DEMONSTRATION, 100 STUDENTS"); return im
@slide
def d010(): return decoy(True)
@slide
def d011(): return decoy(False)

@slide
def d014():
    im, d = base(); header(d, "+21% SPENT")
    bars(d, [("FEES SHOWN UP FRONT", 100, FADE, ""), ("FEES AT CHECKOUT", 121, RED, "+21%")], 140, (400, 330, 1520, 860), bw=360, lab=38)
    ctext(d, (W // 2, 220), "SAME TICKETS · SAME FEES", 40, MUTED)
    footer(d, text="BLAKE, MOSHARY, SWEENEY & TADELIS 2021 · STUBHUB FIELD EXPERIMENT"); return im

@slide
def d016():
    im, d = base(); header(d, "$70 A MONTH · 4 VISITS", size=76)
    cols, s = 10, 120; gx = (W - cols * s) / 2; gy = 290
    visit = {3, 9, 17, 24}
    for i in range(30):
        r, c = divmod(i, cols); x = gx + c * s; y = gy + r * s
        d.rounded_rectangle([x + 10, y + 10, x + s - 10, y + s - 10], radius=14, fill=GREEN if i in visit else None, outline=GREEN if i in visit else FADE, width=5)
    ctext(d, (W // 2, 740), "A TYPICAL MONTH AT THE GYM", 44, INK)
    footer(d, text="DELLAVIGNA & MALMENDIER 2006 · ABOUT 4.3 VISITS A MONTH ON AVERAGE"); return im

@slide
def d017():
    im, d = base(); header(d, "$17 vs $10")
    bars(d, [("MONTHLY MEMBER", 17, RED, "$17+"), ("PAY PER VISIT", 10, GREEN, "$10")], 22, (460, 330, 1460, 860), lab=40)
    ctext(d, (W // 2, 220), "REAL COST OF EACH VISIT", 40, MUTED)
    footer(d, text="DELLAVIGNA & MALMENDIER 2006"); return im

@slide
def d019():
    im, d = base(); header(d, "2× THE BID")
    bars(d, [("PAYING CASH", 1, FADE, "1×"), ("PAYING BY CARD", 2, RED, "ABOUT 2×")], 2.6, (460, 330, 1460, 860), lab=40)
    ctext(d, (W // 2, 220), "AVERAGE BID FOR THE SAME TICKETS", 40, MUTED)
    footer(d, text="PRELEC & SIMESTER 2001"); return im

@slide
def d021(): return month_slide("A MONTH · ALL SEVEN TOGETHER")
@slide
def d022(): return total_slide(True)

@slide
def d023():
    im, d = base(True); header(d, "3 IN 4", True)
    for i in range(4):
        person(d, 510 + i * 300, 560, 300, RED if i < 3 else "#4B5563")
    ctext(d, (W // 2, 840), "LOSE MORE THAN $100,000", 56, CREAM)
    footer(d, True, f"MODEL · {OVER100 * 100:.0f}% OF 20,000 SHOPPERS · NOT FINANCIAL ADVICE"); return im

@slide
def d024():
    im, d = base(); header(d, f"{k10(WON)} WON BACK")
    x0, x1, y0, y1 = 260, 1660, 440, 620
    d.rectangle([x0, y0, x1, y1], fill="#E7B4AA")
    wx = x0 + (x1 - x0) * WON / TOTAL
    d.rectangle([x0, y0, wx, y1], fill=GREEN)
    ctext(d, ((x0 + wx) / 2, (y0 + y1) / 2), f"{kk(round(WON, -4))} BACK", 64, CREAM)
    ctext(d, ((wx + x1) / 2, (y0 + y1) / 2), "STILL LEAKS", 44, RED)
    ctext(d, (W // 2, 330), f"THE {kk(round(TOTAL, -4))} LEAK", 44, MUTED)
    ctext(d, (W // 2, 760), "YEARLY CHECK  ·  FINAL TOTALS  ·  48-HOUR WAIT", 46, INK)
    ctext(d, (W // 2, 840), "MORE THAN HALF, WITH THREE BORING HABITS", 36, MUTED)
    footer(d); return im

@slide
def d025():
    im, d = base(True); header(d, "CODE BELOW", True)
    ctext(d, (W // 2, 480), "RUN 12 DEC 2026", 70, GOLD, "mono")
    ctext(d, (W // 2, 620), "github.com/reid-quant/the-simulated-hours", 54, CREAM, "mono")
    ctext(d, (W // 2, 760), "20,000 SHOPPERS · 30 YEARS · SEED 2026", 40, "#94A3B8", "mono")
    footer(d, True, "MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE"); return im

@slide
def end():
    im = Image.new("RGB", (W, H), "#12161C"); d = ImageDraw.Draw(im)
    f = font(76)
    for i, (t, c) in enumerate([("WHAT MONEY MYTH", "#F3F4F6"), ("SHOULD WE TEST", "#FACC15"), ("NEXT?", "#FACC15")]):
        d.text((112, 330 + i * 96), t, font=f, fill=c)
    d.text((112, 660), "DROP IT IN THE COMMENTS", font=font(34), fill="#F3F4F6")
    d.text((112, 730), "SIMULATION CODE LINKED BELOW", font=font(26, "reg"), fill="#94A3B8")
    d.text((112, H - 70), "MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE", font=font(20, "reg"), fill="#64748B")
    return im

for name, fn in slides.items():
    fn().save(os.path.join(OUT, f"{name}.png"))
print(len(slides), "slides ->", OUT, "| month", round(MONTH), "total", round(TOTAL), "won", round(WON), "tricks", [round(v) for v in TV])
