"""Code-drawn slides for 'The Money Habit That Breaks Most Couples'.
Renders the D slides at 1920x1080 from sim.py (fixed seed),
plus stamp(): puts a REASON / research-credit header on a generated still.
Usage: python3 slides.py <sim.py path> <out dir>
       python3 slides.py --stamp <in.png> "<HEADER>" <out.png>
"""
import sys, os, io, contextlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
CREAM, INK, CHAR = "#F3ECDC", "#141414", "#14181F"
GREEN, RED, GOLD, MUTED, GREY = "#1FA855", "#D92626", "#EAB308", "#8A8270", "#B9AF98"
SLATE = "#4A6382"

def font(size, kind="bold"):
    c = {"bold": ["/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
         "reg": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]}[kind]
    for p in c:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def stamp(src, text, dst):
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im); f = font(64 if len(text) < 26 else 52)
    x0, y0, x1, y1 = d.textbbox((W // 2, 60), text, font=f, anchor="mt")
    d.rounded_rectangle([x0 - 34, y0 - 20, x1 + 34, y1 + 20], radius=14, fill=CREAM, outline=INK, width=5)
    d.text((W // 2, 60), text, font=f, fill=INK, anchor="mt")
    im.save(dst)

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--stamp":
    stamp(sys.argv[2], sys.argv[3], sys.argv[4]); sys.exit()

SIM, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# ---------------- model data (all numbers from sim.py, main run, today's dollars) ----------------
ns = {"__name__": "sim"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(SIM).read(), ns)
ns["build_world"]()
wa, sa, ra, ba, pa = ns["run"]("A")
wb, sb, rb, bb, pb = ns["run"]("B")
med = lambda x: float(np.median(x))
A, B = med(wa), med(wb)
GAP = B - A
stressA, stressB = float(ba.mean()), float(bb.mean())
rateA, rateB = float(ra.mean()), float(rb.mean())

def k(v):  # rounded to $10K, as spoken
    return f"${round(v / 1e4) * 10:.0f}K"

def base(dark=False):
    im = Image.new("RGB", (W, H), CHAR if dark else CREAM)
    return im, ImageDraw.Draw(im)
def header(d, text, dark=False, y=70, size=84):
    d.text((W // 2, y), text, font=font(size), fill=CREAM if dark else INK, anchor="mt")
def sub(d, text, dark=False, y=205):
    d.text((W // 2, y), text, font=font(32, "reg"), fill="#9AA3B2" if dark else MUTED, anchor="mm")
def footer(d, text="MODEL · NOT FINANCIAL ADVICE", dark=False):
    d.text((W // 2, H - 48), text, font=font(24, "reg"), fill="#7C8594" if dark else MUTED, anchor="mb")
def ctext(d, xy, text, size, fill, kind="bold", anchor="mm"):
    d.text(xy, text, font=font(size, kind), fill=fill, anchor=anchor)
def bars(d, items, vmax, box, fmt=k, bw=320):
    x0, y0, x1, y1 = box; n = len(items); gap = (x1 - x0 - n * bw) / (n + 1)
    for j, (lab, val, col) in enumerate(items):
        bx = x0 + gap + j * (bw + gap); top = y1 - (y1 - y0) * val / vmax
        d.rectangle([bx, top, bx + bw, y1], fill=col); ctext(d, (bx + bw / 2, top - 50), fmt(val), 66, col)
        ctext(d, (bx + bw / 2, y1 + 50), lab, 34, INK)
    d.line([x0, y1, x1, y1], fill=INK, width=5)
def box(d, xy, title, lines, col, tsize=48):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=26, fill="#FBF6EA", outline=col, width=8)
    ctext(d, ((x0 + x1) / 2, y0 + 70), title, tsize, col)
    for i, t in enumerate(lines):
        ctext(d, ((x0 + x1) / 2, y0 + 150 + i * 52), t, 32, INK, "reg")

slides = {}
def slide(fn):
    slides[fn.__name__.upper()] = fn; return fn

@slide
def d001():
    im, d = base(); header(d, "20,000 MARRIAGES"); sub(d, "20 YEARS EACH · SAME PAY, SAME MARKETS, SAME SURPRISE BILLS")
    x0, y0, cw, ch = 260, 270, 1400, 640
    rng = np.random.default_rng(7); hi = set(rng.choice(20000, 60, replace=False))
    for i in range(20000):
        r, c = divmod(i, 200); x = x0 + c * cw / 200; y = y0 + r * ch / 100
        d.rectangle([x, y, x + 3, y + 3], fill=GOLD if i in hi else "#A89F88")
    footer(d); return im

@slide
def d002():
    im, d = base(); header(d, f"+{k(GAP)} RICHER"); sub(d, "NET WORTH AFTER 20 YEARS · MEDIAN · TODAY'S DOLLARS")
    bars(d, [("UNCOORDINATED", A, GREY), ("YOURS·MINE·OURS", B, GREEN)], 700e3, (420, 330, 1500, 880), bw=380)
    footer(d); return im

@slide
def d003():
    im, d = base(); header(d, "THE SETUP"); sub(d, "ONE SAVER + ONE SPENDER · 20,000 COUPLES · 20 YEARS")
    items = [("$130K", "COMBINED PAY A YEAR"), ("1 + 1", "A SAVER AND A SPENDER"),
             ("REAL MARKETS", "STOCK RETURNS GO UP AND DOWN"), ("$5K–$15K", "SURPRISE BILLS")]
    for i, (big, small) in enumerate(items):
        x = 300 + (i % 2) * 720; y = 330 + (i // 2) * 300
        d.rounded_rectangle([x, y, x + 600, y + 240], radius=26, fill="#FBF6EA", outline=SLATE, width=6)
        ctext(d, (x + 300, y + 95), big, 72 if len(big) < 8 else 52, INK); ctext(d, (x + 300, y + 180), small, 28, MUTED, "reg")
    footer(d); return im

@slide
def d004():
    im, d = base(); header(d, f"ABOUT {k(A)}"); sub(d, "UNCOORDINATED SEPARATE ACCOUNTS · MEDIAN NET WORTH AFTER 20 YEARS")
    bars(d, [("UNCOORDINATED", A, GREY)], 700e3, (660, 330, 1260, 820), bw=380)
    ctext(d, (W // 2, 940), f"~{stressA:.0f} HIGH-STRESS YEARS (OVER $5K OF CARD DEBT)", 40, RED)
    footer(d); return im

@slide
def d005():
    im, d = base(); header(d, f"ABOUT {k(B)}"); sub(d, "YOURS, MINE AND OURS · MEDIAN NET WORTH AFTER 20 YEARS")
    bars(d, [("UNCOORDINATED", A, GREY), ("YOURS·MINE·OURS", B, GREEN)], 700e3, (420, 330, 1500, 820), bw=380)
    ctext(d, (W // 2, 940), f"HIGH-STRESS YEARS:  ~{stressA:.0f}  →  ALMOST ZERO ({stressB:.2f})", 44, INK)
    footer(d); return im

@slide
def d006():
    im, d = base(); header(d, "230 COUPLES, RANDOMLY ASSIGNED", size=72); sub(d, "ENGAGED OR NEWLYWED · FOLLOWED FOR TWO YEARS")
    box(d, (150, 330, 650, 760), "SEPARATE", ["told to keep", "separate accounts"], GREY)
    box(d, (710, 330, 1210, 760), "JOINT", ["told to open", "a joint account"], GREEN)
    box(d, (1270, 330, 1770, 760), "THEIR CHOICE", ["did whatever", "they wanted"], SLATE, 44)
    ctext(d, (W // 2, 860), "JOINT: HIGHER RELATIONSHIP QUALITY AFTER 2 YEARS", 42, GREEN)
    footer(d, "OLSON, RICK, SMALL & FINKEL (2023), JOURNAL OF CONSUMER RESEARCH"); return im

@slide
def d007():
    im, d = base(True); header(d, "2 IN 5", True, y=170, size=220)
    ctext(d, (W // 2, 560), "PARTNERED ADULTS HAVE KEPT A MONEY SECRET", 48, CREAM)
    ctext(d, (W // 2, 630), "A HIDDEN PURCHASE, DEBT, CARD OR ACCOUNT", 34, "#9AA3B2", "reg")
    for i in range(5):
        x = 660 + i * 130
        col = GOLD if i < 2 else "#3B4352"
        d.ellipse([x - 32, 740, x + 32, 804], fill=col); d.rounded_rectangle([x - 48, 812, x + 48, 900], radius=30, fill=col)
    footer(d, "BANKRATE / YOUGOV SURVEY, JAN 2025 · 1,089 ADULTS IN A RELATIONSHIP", True); return im

@slide
def d008():
    im, d = base(); header(d, "YOURS · MINE · OURS")
    d.rounded_rectangle([760, 190, 1160, 290], radius=20, fill=SLATE); ctext(d, (960, 240), "BOTH PAYCHECKS", 36, CREAM)
    d.line([960, 290, 960, 340], fill=INK, width=8); d.polygon([(940, 335), (980, 335), (960, 360)], fill=INK)
    d.rounded_rectangle([560, 365, 1360, 700], radius=30, fill="#FBF6EA", outline=GREEN, width=10)
    ctext(d, (960, 420), "OURS  (FIRST)", 54, GREEN)
    for i, t in enumerate(["rent · groceries · utilities", "emergency cushion", "18% automated investing"]):
        ctext(d, (960, 500 + i * 60), t, 36, INK, "reg")
    for x, lab in ((560, "YOURS"), (1060, "MINE")):
        d.line([960, 700, x + 150, 790], fill=INK, width=6)
        d.rounded_rectangle([x, 790, x + 300, 950], radius=26, fill="#FBF6EA", outline=GOLD, width=8)
        ctext(d, (x + 150, 845), lab, 48, INK); ctext(d, (x + 150, 905), "equal fun money", 28, MUTED, "reg")
    return im

@slide
def d009():
    im, d = base(); header(d, "THE SAVINGS GAP"); sub(d, "SHARE OF PAY SAVED, AVERAGE OVER 20 YEARS")
    bars(d, [("YOURS·MINE·OURS", rateB, GREEN), ("UNCOORDINATED", rateA, RED)], 0.22, (420, 330, 1500, 880),
         fmt=lambda v: f"{v * 100:.0f}%", bw=380)
    footer(d); return im

@slide
def d010():
    im, d = base(); header(d, "20 YEARS OF COMPOUNDING"); sub(d, "MEDIAN NET WORTH · BANDS SHOW THE MIDDLE 80% OF COUPLES")
    x0, y0, x1, y1 = 240, 280, 1380, 900; vmax = 1.0e6
    X = lambda t: x0 + (x1 - x0) * (t + 1) / 20
    Y = lambda v: y1 - (y1 - y0) * min(max(v, -1e5), vmax) / vmax
    for v in range(0, 1_000_001, 250_000):
        d.line([x0, Y(v), x1, Y(v)], fill="#D9CFB8", width=2); ctext(d, (x0 - 20, Y(v)), f"${v // 1000}K", 26, MUTED, "reg", "rm")
    for p, col, lab in ((pa, GREY, "UNCOORDINATED"), (pb, GREEN, "YOURS·MINE·OURS")):
        lo, mid, hi = (np.percentile(p, q, axis=0) for q in (10, 50, 90))
        poly = [(X(t), Y(hi[t])) for t in range(20)] + [(X(t), Y(lo[t])) for t in reversed(range(20))]
        band = Image.new("RGBA", (W, H)); ImageDraw.Draw(band).polygon(poly, fill=(*Image.new("RGB", (1, 1), col).getpixel((0, 0)), 60))
        im.paste(band, (0, 0), band); d = ImageDraw.Draw(im)
        d.line([(X(t), Y(mid[t])) for t in range(20)], fill=col, width=9)
        ctext(d, (X(19) + 12, Y(mid[19])), f"{lab}  {k(mid[19])}", 30, col, "bold", "lm")
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    for t in (4, 9, 14, 19):
        ctext(d, (X(t), y1 + 34), f"YEAR {t + 1}", 26, MUTED, "reg")
    footer(d); return im

@slide
def d011():
    im, d = base(); header(d, "ONE SHARED NUMBER"); sub(d, "PURCHASES FROM THE SHARED ACCOUNT")
    d.line([200, 560, 1720, 560], fill=GOLD, width=14); ctext(d, (960, 510), "$200", 80, INK)
    ctext(d, (960, 680), "UNDER THE LINE: ZERO APPROVAL", 50, GREEN)
    ctext(d, (960, 400), "ABOVE THE LINE: A 2-MINUTE CHECK-IN", 50, SLATE)
    ctext(d, (960, 830), "not for permission · for alignment", 36, MUTED, "reg")
    return im

@slide
def d012():
    im, d = base(); header(d, "THE 15-MINUTE MONEY DATE"); sub(d, "FIRST SUNDAY OF EVERY MONTH · THREE NUMBERS")
    for i, (t, s) in enumerate([("1", "EMERGENCY CUSHION"), ("2", "TOTAL SAVINGS"), ("3", "BIG EXPENSES|NEXT 30 DAYS")]):
        x = 170 + i * 540
        d.rounded_rectangle([x, 340, x + 480, 780], radius=28, fill="#FBF6EA", outline=GOLD, width=8)
        ctext(d, (x + 240, 480), t, 140, GOLD); [ctext(d, (x + 240, 650 + j * 48), part, 36, INK) for j, part in enumerate(s.split("|"))]
    return im

@slide
def d013():
    im, d = base(); header(d, "FIX THE PLUMBING")
    for i, t in enumerate(["FUND \"OURS\" FIRST: BILLS, CUSHION, SAVINGS", "GUILT-FREE \"YOURS\" AND \"MINE\"",
                           "ONE SHARED CHECK-IN NUMBER", "A CALM 15-MINUTE MONTHLY MONEY DATE"]):
        y = 260 + i * 170
        d.ellipse([260, y, 360, y + 100], fill=GREEN); ctext(d, (310, y + 50), str(i + 1), 54, CREAM)
        ctext(d, (410, y + 50), t, 50, INK, "bold", "lm")
    return im

# The end card is the shared drawn subscribe card (Jesse, 12 Dec), not drawn here:
# Higgsfield sandbox ~/shared/endcard_1080.png, used for every episode.

if __name__ == "__main__":
    for name, fn in slides.items():
        fn().save(os.path.join(OUT, f"{name}.png"))
    print("rendered", len(slides), dict(A=A, B=B, gap=GAP, stressA=stressA, stressB=stressB, rateA=rateA, rateB=rateB))
