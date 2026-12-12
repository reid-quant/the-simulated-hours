"""Code-drawn slides for 'Why Buying Your "Dream House" Makes You Less Happy'.
Renders D001-D017 and the Channel End Card at 1920x1080. Every number comes from sim.py (fixed seed).
Usage: python3 slides.py <sim.py path> <out dir>
"""
import sys, os, io, contextlib, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SIM, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
CREAM, INK = "#F3ECDC", "#141414"
GREEN, RED, GOLD, MUTED, LO = "#1FA855", "#D92626", "#EAB308", "#8A8270", "#B9AF98"

def font(size, kind="bold"):
    c = {"bold": ["/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf",
                  "/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
         "reg": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
         "mono": ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]}[kind]
    for p in c:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

# ---------------- model data ----------------
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(SIM).read(), ns)
Dm, Mm = ns["D"], ns["M"]
med = lambda x, k=-4: round(float(np.median(x)), k)
NET_D, NET_M = med(Dm["net"]), med(Mm["net"])
CASH_D, CASH_M = med(Dm["cash"]), med(Mm["cash"])
EQ_D, EQ_M = med(Dm["equity"]), med(Mm["equity"])
OOP_D, OOP_M = med(Dm["oop"]), med(Mm["oop"])
OOP_GAP = med(Dm["oop"] - Mm["oop"])
EQ_GAP, CASH_GAP = med(Dm["equity"] - Mm["equity"]), med(Mm["cash"] - Dm["cash"])
HOURS = round(Dm["hours"] - Mm["hours"], -2)
WORK_YEARS = HOURS / 2080
HRS_WEEK = round(HOURS / ns["YEARS"] / 46)
DEBT_D, DEBT_M = Dm["debt"].mean(), Mm["debt"].mean()
WIN = (Dm["net"] > Mm["net"]).mean()
WIN_HOT = (Dm["net"][ns["hot"]] > Mm["net"][ns["hot"]]).mean()
pd_, cd_, sd_ = ns["HOUSES"]["dream"]; pm_, cm_, sm_ = ns["HOUSES"]["modest"]
ap = ns["annual_payment"]
PARTS = [("BIGGER MORTGAGE", (ap(pd_ * .9, ns["MORTGAGE_RATE"]) - ap(pm_ * .9, ns["MORTGAGE_RATE"])) / 12),
         ("TAXES + INSURANCE", (pd_ - pm_) * (ns["PROP_TAX"] + ns["INSURANCE"]) / 12),
         ("UPKEEP", (pd_ - pm_) * ns["MAINTENANCE"] / 12),
         ("SIZE COSTS", (sd_ - sm_) / 12),
         ("EXTRA DRIVING", 2 * (cd_ - cm_) * ns["MILES_PER_MIN"] * ns["COST_PER_EXTRA_MILE"] * ns["WORK_DAYS"] / 12)]
GAP_MO = round(ns["GAP1"] / 12, -2)

def money(v):
    return f"${v/1e6:.2f}M" if abs(v) >= 1e6 else f"${v/1e3:.0f}K"

# ---------------- helpers ----------------
def base():
    im = Image.new("RGB", (W, H), CREAM); return im, ImageDraw.Draw(im)
def header(d, text, y=70, size=84):
    while d.textlength(text, font=font(size)) > W - 200: size -= 4
    d.text((W // 2, y), text, font=font(size), fill=INK, anchor="mt")
def footer(d):
    d.text((W // 2, H - 48), "MODEL · NOT FINANCIAL ADVICE", font=font(24, "reg"), fill=MUTED, anchor="mb")
def ctext(d, xy, text, size, fill, kind="bold", anchor="mm"):
    d.text(xy, text, font=font(size, kind), fill=fill, anchor=anchor)
def person(d, cx, cy, s, color):
    r = s * 0.22
    d.ellipse([cx - r, cy - s * 0.5, cx + r, cy - s * 0.5 + 2 * r], fill=color)
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.02, cx + s * 0.32, cy + s * 0.5], radius=int(s * 0.18), fill=color)
def house(d, cx, cy, s, color):
    d.polygon([(cx - s * .5, cy - s * .05), (cx, cy - s * .5), (cx + s * .5, cy - s * .05)], fill=color)
    d.rectangle([cx - s * .38, cy - s * .05, cx + s * .38, cy + s * .45], fill=color)
    d.rectangle([cx - s * .08, cy + s * .15, cx + s * .08, cy + s * .45], fill=CREAM)
def grid(d, n, cols, hi, box, chi, clo=LO, icon=person):
    x0, y0, x1, y1 = box; rows = math.ceil(n / cols)
    s = min((x1 - x0) / cols, (y1 - y0) / rows)
    gx = x0 + ((x1 - x0) - s * cols) / 2; gy = y0 + ((y1 - y0) - s * rows) / 2
    for i in range(n):
        r, c = divmod(i, cols)
        icon(d, gx + s * c + s / 2, gy + s * r + s / 2, s * 0.8, chi if i < hi else clo)
def bars(d, items, vmax, box=(360, 300, 1560, 800)):
    x0, y0, x1, y1 = box; n = len(items); bw = 320; gap = (x1 - x0 - n * bw) / (n + 1)
    tops = []
    for k, (lab, val, col) in enumerate(items):
        bx = x0 + gap + k * (bw + gap); top = y1 - (y1 - y0) * val / vmax
        d.rectangle([bx, top, bx + bw, y1], fill=col)
        ctext(d, (bx + bw / 2, top - 50), money(val), 72, col)
        ctext(d, (bx + bw / 2, y1 + 50), lab, 40, INK); tops.append((bx, top, bx + bw))
    d.line([x0, y1, x1, y1], fill=INK, width=5); return tops

slides = {}
def slide(fn):
    slides[fn.__name__.upper()] = fn; return fn

@slide
def d001():
    im, d = base(); header(d, f"{ns['N']:,} LIVES")
    x0, y0, cw, ch = 260, 230, 1400, 700
    rng = np.random.default_rng(7); hi = set(rng.choice(ns["N"], 60, replace=False))
    for i in range(ns["N"]):
        r, c = divmod(i, 200); x = x0 + c * cw / 200; y = y0 + r * ch / 100
        d.rectangle([x, y, x + 3, y + 3], fill=GREEN if i in hi else "#A89F88")
    footer(d); return im

@slide
def d002():
    im, d = base(); header(d, f"ABOUT ${round(NET_M - NET_D, -5)/1e3:.0f}K POORER")
    bars(d, [("DREAM HOUSE", NET_D, RED), ("SMALLER HOUSE", NET_M, GREEN)], NET_M * 1.15)
    ctext(d, (W // 2, 960), "TYPICAL NET WORTH AFTER 30 YEARS · TODAY'S DOLLARS", 28, MUTED, "reg")
    footer(d); return im

@slide
def d003():
    im, d = base(); header(d, f"+${GAP_MO:,.0f} / MONTH")
    tot = sum(v for _, v in PARTS); x = 220; x1 = 1700; y0, y1 = 420, 620
    cols = [RED, "#B45309", GOLD, MUTED, "#475569"]
    for k, ((lab, v), col) in enumerate(zip(PARTS, cols)):
        w = (x1 - 220) * v / tot
        d.rectangle([x, y0, x + w, y1], fill=col)
        up = k % 2 == 1; lvl = 60 + (70 if k in (3, 4) else 0)
        yy = y0 - lvl if up else y1 + lvl
        d.line([x + w / 2, y0 if up else y1, x + w / 2, yy + (20 if up else -20)], fill=INK, width=3)
        ctext(d, (x + w / 2, yy - 5 if up else yy + 5), f"{lab} ${round(v, -1):,.0f}", 30, INK)
        x += w
    ctext(d, (W // 2, 860), "EXTRA COST OF THE DREAM HOUSE, YEAR ONE", 34, MUTED, "reg")
    footer(d); return im

@slide
def d004():
    im, d = base(); header(d, f"+{cd_ - cm_} MIN EACH WAY")
    x0, y = 260, 620; per = 28
    xm, xd = x0 + cm_ * per, x0 + cd_ * per
    d.line([x0, y, xd, y], fill=INK, width=14)
    d.line([xm, y, xd, y], fill=RED, width=14)
    d.rectangle([x0 - 60, y - 170, x0 + 60, y - 20], fill=INK); ctext(d, (x0, y + 70), "WORK", 40, INK)
    house(d, xm, y - 90, 130, GREEN); ctext(d, (xm, y + 70), f"{cm_} MIN", 40, GREEN)
    house(d, xd, y - 120, 200, RED); ctext(d, (xd, y + 70), f"{cd_} MIN", 40, RED)
    footer(d); return im

@slide
def d005():
    im, d = base(); header(d, f"{HRS_WEEK} HOURS A WEEK")
    days = ["MON", "TUE", "WED", "THU", "FRI"]; bw = 200; gap = 90; x0 = (W - 5 * bw - 4 * gap) / 2
    for k, dn in enumerate(days):
        x = x0 + k * (bw + gap)
        d.rectangle([x, 380, x + bw, 780], fill=RED); ctext(d, (x + bw / 2, 580), "1 HR", 54, CREAM)
        ctext(d, (x + bw / 2, 830), dn, 40, INK)
    d.line([x0 - 40, 780, W - x0 + 40, 780], fill=INK, width=5)
    footer(d); return im

@slide
def d006():
    im, d = base(); header(d, f"{HOURS:,.0f} HOURS")
    n = int(HOURS / 100); cols = 14; s = 100; x0 = (W - cols * s) / 2; y0 = 300
    for i in range(n):
        r, c = divmod(i, cols)
        d.rectangle([x0 + c * s + 5, y0 + r * s + 5, x0 + (c + 1) * s - 5, y0 + (r + 1) * s - 5], fill=RED)
    ctext(d, (W // 2, 880), "EACH BLOCK = 100 HOURS IN TRAFFIC · 30 YEARS", 30, MUTED, "reg")
    footer(d); return im

@slide
def d007():
    im, d = base(); header(d, f"{int(WORK_YEARS)}+ WORK YEARS")
    bw = 360; gap = 50; n = math.ceil(WORK_YEARS); x0 = (W - n * bw - (n - 1) * gap) / 2
    for k in range(n):
        x = x0 + k * (bw + gap); fr = min(1, WORK_YEARS - k)
        d.rectangle([x, 380, x + bw, 760], outline=INK, width=6)
        d.rectangle([x, 380, x + bw * fr, 760], fill=RED)
        d.rectangle([x, 380, x + bw, 760], outline=INK, width=6)
        if fr == 1: ctext(d, (x + bw / 2, 570), f"YEAR {k + 1}", 54, CREAM)
    ctext(d, (W // 2, 850), f"{HOURS:,.0f} HOURS ÷ 2,080 HOURS IN A FULL-TIME YEAR = {WORK_YEARS:.1f}", 30, MUTED, "reg")
    footer(d); return im

@slide
def d008():
    im, d = base(); header(d, "MONEY THAT NEVER COMES BACK")
    labs = ["INTEREST", "TAXES", "INSURANCE", "UPKEEP", "REPAIRS"]; s = 220; gap = 90; x0 = (W - 5 * s - 4 * gap) / 2
    for k, lab in enumerate(labs):
        cx = x0 + k * (s + gap) + s / 2; cy = 540
        d.ellipse([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], outline=INK, width=8)
        ctext(d, (cx, cy), "$", 120, RED); ctext(d, (cx, cy + s / 2 + 60), lab, 38, INK)
    footer(d); return im

@slide
def d009():
    im, d = base(); header(d, f"+{money(OOP_GAP)}")
    bars(d, [("DREAM HOUSE", OOP_D, RED), ("SMALLER HOUSE", OOP_M, GREEN)], OOP_D * 1.2)
    ctext(d, (W // 2, 960), "PAID OVER 30 YEARS THAT NEVER BECAME EQUITY", 28, MUTED, "reg")
    footer(d); return im

@slide
def d010():
    n = round(1 / DEBT_D); im, d = base(); header(d, f"1 IN {n}")
    grid(d, n, n, 1, (460, 330, 1460, 800), RED)
    ctext(d, (W // 2, 880), f"DREAM HOUSE: PUSHED INTO DEBT IN {DEBT_D*100:.0f}% OF LIVES", 32, MUTED, "reg")
    footer(d); return im

@slide
def d011():
    im, d = base(); header(d, "UNDER 1 IN 100")
    assert DEBT_M < 0.01
    grid(d, 100, 20, 0, (160, 260, 1760, 860), RED, GREEN)
    ctext(d, (W // 2, 900), f"SMALLER HOUSE: {DEBT_M*100:.1f}% OF LIVES", 32, MUTED, "reg")
    footer(d); return im

@slide
def d012():
    im, d = base(); header(d, f"+{money(EQ_GAP)} EQUITY")
    bars(d, [("DREAM HOUSE", EQ_D, GOLD), ("SMALLER HOUSE", EQ_M, LO)], CASH_M * 1.15)
    ctext(d, (W // 2, 960), "HOME EQUITY AFTER 30 YEARS", 28, MUTED, "reg")
    footer(d); return im

@slide
def d013():
    im, d = base(); header(d, f"+{money(CASH_GAP)} INVESTED")
    bars(d, [("DREAM HOUSE", CASH_D, LO), ("SMALLER HOUSE", CASH_M, GREEN)], CASH_M * 1.15)
    ctext(d, (W // 2, 960), "INVESTED SAVINGS AFTER 30 YEARS", 28, MUTED, "reg")
    footer(d); return im

@slide
def d014():
    assert EQ_GAP < CASH_GAP / 2
    im, d = base(); header(d, "LESS THAN HALF")
    x0, x1 = 260, 1660; w = x1 - x0
    d.rectangle([x0, 400, x1, 560], fill=GREEN); ctext(d, (x1 - 30, 480), f"{money(CASH_GAP)} INVESTMENT GAP", 44, CREAM, anchor="rm")
    d.rectangle([x0, 620, x0 + w * EQ_GAP / CASH_GAP, 780], fill=GOLD); ctext(d, (x0 + 30, 700), f"{money(EQ_GAP)} EXTRA EQUITY", 44, INK, anchor="lm")
    footer(d); return im

@slide
def d015():
    n = round(1 / WIN); im, d = base(); header(d, f"1 IN {n}")
    grid(d, n, n, 1, (210, 380, 1710, 760), GOLD, icon=house)
    ctext(d, (W // 2, 860), f"DREAM HOUSE ENDS RICHER IN {WIN*100:.0f}% OF LIVES", 32, MUTED, "reg")
    footer(d); return im

@slide
def d016():
    n = round(1 / WIN_HOT); im, d = base(); header(d, f"1 IN {n}")
    grid(d, n, n, 1, (360, 340, 1560, 760), GOLD, icon=house)
    ctext(d, (W // 2, 860), f"HOTTEST 10% OF HOUSING MARKETS · {WIN_HOT*100:.0f}% OF LIVES", 32, MUTED, "reg")
    footer(d); return im

@slide
def d017():
    im, d = base(); header(d, "CODE BELOW")
    ctext(d, (W // 2, 470), "SIMULATION RUN 12 DEC 2026", 56, INK, "mono")
    ctext(d, (W // 2, 580), f"{ns['N']:,} LIVES · {ns['YEARS']} YEARS · SEED {ns['SEED']}", 44, MUTED, "mono")
    ctext(d, (W // 2, 720), "github.com/reid-quant/the-simulated-hours", 48, GREEN, "mono")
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
    print("rendered", len(slides), "| gap/mo", GAP_MO, [(l, round(v)) for l, v in PARTS], "hours", HOURS, "wy", round(WORK_YEARS, 2),
          "debt", round(DEBT_D, 3), round(DEBT_M, 3), "win", round(WIN, 3), round(WIN_HOT, 3))
