"""Code-drawn slides for 'The Real Math of Quitting Your Job to Start a Business'.
Renders the D slides at 1920x1080 from sim.py (fixed seed), plus stamp(): puts a
CHAPTER N header on a generated still.
Usage: python3 slides.py <sim.py path> <out dir>
       python3 slides.py --stamp <in.png> "<HEADER>" <out.png>
"""
import sys, os, io, contextlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
CREAM, INK, CHAR = "#F3ECDC", "#141414", "#14181F"
GREEN, RED, GOLD, MUTED, GREY, TEAL = "#1FA855", "#D92626", "#EAB308", "#8A8270", "#B9AF98", "#1C8C8C"
GRID = "#D9CFB8"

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
    d = ImageDraw.Draw(im); f = font(64)
    x0, y0, x1, y1 = d.textbbox((W // 2, 60), text, font=f, anchor="mt")
    d.rounded_rectangle([x0 - 34, y0 - 20, x1 + 34, y1 + 20], radius=14, fill=CREAM, outline=INK, width=5)
    d.text((W // 2, 60), text, font=f, fill=INK, anchor="mt")
    im.save(dst)

if len(sys.argv) > 1 and sys.argv[1] == "--stamp":
    stamp(sys.argv[2], sys.argv[3], sys.argv[4]); sys.exit()

SIM, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(SIM).read(), ns)
ct, sb, N = ns["ct"], ns["sb"], ns["N"]
pc = lambda x: round(100 * float(np.mean(x)), 1)  # one decimal, then shown half-up as in sim_output.txt
P0 = lambda v: f"{int(v + 0.5)}%"
ct_alive, ct_broke = pc(ct["alive"]), pc(~ct["alive"])
sb_full, sb_kill, sb_still, sb_broke = pc(sb["quit_month"] > 0), pc(sb["state"] == 2), pc(sb["state"] == 0), pc(sb["state"] == 3)
sb_cash, ct_cash = float(np.median(sb["cash_end"])), float(np.median(ct["cash_end"]))
kc = sb["kill_cash"][sb["state"] == 2]; kill_cash = float(np.median(kc))
ratio = int(sb_full + 0.5) / int(ct_alive + 0.5)

def money(v): return f"${v/1e3:,.0f}K"
def base(dark=False):
    im = Image.new("RGB", (W, H), CHAR if dark else CREAM); return im, ImageDraw.Draw(im)
def header(d, text, dark=False, y=70, size=84):
    d.text((W // 2, y), text, font=font(size), fill=CREAM if dark else INK, anchor="mt")
def sub(d, text, dark=False, y=205):
    d.text((W // 2, y), text, font=font(32, "reg"), fill="#9AA3B2" if dark else MUTED, anchor="mm")
def footer(d, dark=False, text="MODEL · NOT FINANCIAL ADVICE"):
    d.text((W // 2, H - 48), text, font=font(24, "reg"), fill="#7C8594" if dark else MUTED, anchor="mb")
def ctext(d, xy, text, size, fill, kind="bold", anchor="mm"):
    d.text(xy, text, font=font(size, kind), fill=fill, anchor=anchor)
def hbar(d, y, parts, x0=260, x1=1660, h=110, labels=True):
    """stacked horizontal bar: parts = [(pct, color, label)]"""
    x = x0
    for p, col, lab in parts:
        w = (x1 - x0) * p / 100
        if w > 0:
            d.rectangle([x, y, x + w, y + h], fill=col, outline=INK, width=3)
            if labels and w > 150:
                ctext(d, (x + w / 2, y + h / 2), P0(p), 54, CREAM)
        x += w
    for k, (p, col, lab) in enumerate(parts):
        ctext(d, (x0 + k * 470, y + h + 50), f"■ {lab}", 32, col, anchor="lm")

slides = {}
def slide(fn):
    slides[fn.__name__.upper()] = fn; return fn

@slide
def d001():
    im, d = base(); header(d, "20,000 FOUNDERS"); sub(d, "ONE IDEA EACH · PLAYED TWO WAYS · FIVE YEARS")
    x0, y0, cw, ch = 260, 270, 1400, 640
    rng = np.random.default_rng(7); hi = set(rng.choice(20000, 60, replace=False))
    for i in range(20000):
        r, c = divmod(i, 200); x = x0 + c * cw / 200; y = y0 + r * ch / 100
        d.rectangle([x, y, x + 3, y + 3], fill=GOLD if i in hi else "#A89F88")
    footer(d); return im

@slide
def d002():
    im, d = base(); header(d, "THE SETUP"); sub(d, "SAME PERSON · SAME IDEA · SAME LUCK IN BOTH LIVES")
    rows = [("$35K", "IN SAVINGS ON DAY ONE"), ("$3,000", "CORE LIVING BILLS A MONTH"),
            ("1 IDEA", "SAME BUSINESS ODDS IN BOTH PATHS"), ("60 MONTHS", "FIVE YEARS TO MAKE IT WORK")]
    for k, (a, b) in enumerate(rows):
        y = 330 + k * 150
        ctext(d, (760, y), a, 72, GOLD if k == 0 else INK, anchor="rm"); ctext(d, (820, y), b, 40, INK, "reg", "lm")
    footer(d); return im

@slide
def d003():
    im, d = base(); header(d, f"COLD TURKEY: {P0(ct_alive)} SURVIVED"); sub(d, "QUIT ON DAY ONE · SHARE OF RUNS AFTER FIVE YEARS")
    hbar(d, 430, [(ct_alive, GREEN, "STILL IN BUSINESS"), (ct_broke, RED, "RAN OUT OF CASH")])
    footer(d); return im

@slide
def d004():
    im, d = base(); header(d, f"SIDE-BUILDER: {P0(sb_full)} WENT FULL-TIME"); sub(d, "KEPT THE JOB · SHARE OF RUNS AFTER FIVE YEARS")
    hbar(d, 430, [(sb_full, GREEN, "WENT FULL-TIME"), (sb_kill, GOLD, "KILL SWITCH"), (sb_still, GREY, "STILL BUILDING")])
    ctext(d, (W // 2, 760), f"WENT BROKE: {P0(sb_broke)}", 64, GREEN)
    footer(d); return im

def cash_bars(d, dark=False):
    x0, y1, bw, vmax = 560, 880, 320, 140e3
    for j, (lab, v, col) in enumerate([("COLD TURKEY", ct_cash, RED), ("SIDE-BUILDER", sb_cash, GREEN)]):
        bx = x0 + j * 480; top = y1 - 560 * v / vmax
        d.rectangle([bx, top, bx + bw, y1], fill=col); ctext(d, (bx + bw / 2, top - 50), money(round(v, -3)), 66, col)
        ctext(d, (bx + bw / 2, y1 + 50), lab, 36, INK)
    d.line([400, y1, 1520, y1], fill=INK, width=5)

@slide
def d005():
    im, d = base(); header(d, f"{money(round(sb_cash, -3))} IN THE BANK"); sub(d, "MEDIAN CASH AFTER FIVE YEARS, ALL RUNS (BROKE FOUNDERS BACK AT A JOB)")
    cash_bars(d); footer(d); return im

def compare(d, y0=330):
    rows = [("ESCAPED THE 9-TO-5", ct_alive, sb_full), ("WENT BROKE", ct_broke, sb_broke)]
    ctext(d, (1060, y0), "COLD TURKEY", 36, RED); ctext(d, (1460, y0), "SIDE-BUILDER", 36, GREEN)
    for k, (lab, a, b) in enumerate(rows):
        y = y0 + 150 + k * 190
        ctext(d, (300, y), lab, 44, INK, anchor="lm")
        ctext(d, (1060, y), P0(a), 100, RED); ctext(d, (1460, y), P0(b), 100, GREEN)
        d.line([280, y + 85, 1640, y + 85], fill=GRID, width=3)

@slide
def d006():
    im, d = base(); header(d, "ABOUT A THIRD BETTER ODDS"); sub(d, f"{P0(sb_full)} VS {P0(ct_alive)} = {ratio:.2f}x · SAME IDEAS, SAME TALENT")
    compare(d); footer(d); return im

@slide
def d007():
    im, d = base(); header(d, "HOW FAST THE RUNWAY ENDS"); sub(d, "SHARE OF COLD-TURKEY FOUNDERS STILL SOLVENT, BY MONTH")
    x0, y0, x1, y1 = 300, 290, 1640, 870
    bm = ct["broke_month"]; months = np.arange(0, 61)
    alive = [100 * float(np.mean((bm < 0) | (bm > m))) for m in months]
    X = lambda m: x0 + (x1 - x0) * m / 60; Y = lambda v: y1 - (y1 - y0) * v / 100
    for t in (25, 50, 75, 100):
        d.line([x0, Y(t), x1, Y(t)], fill=GRID, width=2); ctext(d, (x0 - 18, Y(t)), f"{t}%", 28, INK, "reg", "rm")
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    for m in (0, 12, 24, 36, 48, 60):
        ctext(d, (X(m), y1 + 32), f"MONTH {m}", 26, INK, "reg")
    d.line([X(0), Y(100), X(60), Y(100)], fill=GREEN, width=6)
    ctext(d, (X(60), Y(100) - 34), "SIDE-BUILDER: NEVER BROKE", 30, GREEN, anchor="rm")
    d.line([(X(m), Y(a)) for m, a in zip(months, alive)], fill=RED, width=9, joint="curve")
    m12 = alive[12]; cx, cy = X(12), Y(m12)
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], outline=GOLD, width=7)
    ctext(d, (cx + 50, cy + 10), f"{m12:.0f}% LEFT AFTER YEAR ONE", 40, RED, anchor="lm")
    footer(d); return im

def credit(title, big, line1, line2, src, dark=False):
    im, d = base(dark); header(d, title, dark)
    ctext(d, (W // 2, 440), big, 190, GOLD)
    ctext(d, (W // 2, 620), line1, 48, CREAM if dark else INK)
    ctext(d, (W // 2, 700), line2, 40, "#9AA3B2" if dark else MUTED, "reg")
    footer(d, dark, src); return im

@slide
def d008():
    return credit("OPTIMISM BIAS", "81%", "OF 2,994 FOUNDERS RATED THEIR OWN ODDS 7 OUT OF 10 OR BETTER",
                  "ONE IN THREE SAID 10 OUT OF 10",
                  "Cooper, Woo & Dunkelberg (1988), Journal of Business Venturing")

@slide
def d009():
    return credit("KEEP THE DAY JOB", "-33%", "FAILURE RISK FOR FOUNDERS WHO KEPT THEIR JOBS",
                  "5,000+ U.S. FOUNDERS · HYBRID VS FULL-TIME ENTRY",
                  "Raffiee & Feng (2014), Academy of Management Journal")

@slide
def d010():
    return credit("SCARCITY TAXES YOUR BRAIN", "= 1 NIGHT", "MONEY WORRY CUT PROBLEM-SOLVING SCORES",
                  "ABOUT AS MUCH AS LOSING A FULL NIGHT OF SLEEP",
                  "Mani, Mullainathan, Shafir & Zhao (2013), Science", dark=True)

@slide
def d011():
    im, d = base(); header(d, f"{P0(sb_kill)} HIT THE KILL SWITCH"); sub(d, "SIDE-BUILDERS WHOSE IDEA WASN'T BRINGING IN REAL MONEY BY MONTH 18")
    x0, y1, bw, vmax = 560, 860, 320, 70e3
    for j, (lab, v, col) in enumerate([("SAVINGS AT START", 35e3, GREY), ("SAVINGS AT MONTH 18", kill_cash, GREEN)]):
        bx = x0 + j * 480; top = y1 - 520 * v / vmax
        d.rectangle([bx, top, bx + bw, y1], fill=col); ctext(d, (bx + bw / 2, top - 50), money(round(v, -3)), 66, col)
        ctext(d, (bx + bw / 2, y1 + 50), lab, 34, INK)
    d.line([400, y1, 1520, y1], fill=INK, width=5)
    ctext(d, (W // 2, 990), "ZERO DEBT · FREE TO TRY A BETTER IDEA", 36, INK)
    return im

@slide
def d012():
    im, d = base(); header(d, "THE NUMBER THAT UNLOCKS YOUR NOTICE", size=66); sub(d, "ONE TYPICAL SIDE-BUILDER RUN · BUSINESS REVENUE PER MONTH")
    qm = sb["quit_month"]; target = int(np.median(qm[qm > 0]))
    i = int(np.flatnonzero(qm == target)[0])
    P, T, noise = ns["P"][i], ns["T"][i], ns["noise"][i]
    eff, rev = 0.0, []
    for m in range(36):
        eff += ns["SIDE_SPEED"] if m < target else 1.0
        rev.append(P * (1 - np.exp(-eff / T)) * noise[m])
    x0, y0, x1, y1 = 300, 290, 1640, 870; vmax = max(6000, max(rev) * 1.1)
    X = lambda m: x0 + (x1 - x0) * m / 36; Y = lambda v: y1 - (y1 - y0) * v / vmax
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    for m in (0, 12, 24, 36):
        ctext(d, (X(m), y1 + 32), f"MONTH {m}", 26, INK, "reg")
    d.line([x0, Y(ns["BILLS"]), x1, Y(ns["BILLS"])], fill=RED, width=5)
    ctext(d, (x0 + 10, Y(ns["BILLS"]) - 30), "CORE BILLS $3,000 A MONTH", 32, RED, anchor="lm")
    d.line([(X(m + 1), Y(v)) for m, v in enumerate(rev)], fill=GREEN, width=9, joint="curve")
    cx = X(target); d.line([cx, y0, cx, y1], fill=GOLD, width=6)
    ctext(d, (cx - 20, y0 + 30), f"QUITS AT MONTH {target}", 38, INK, anchor="rm")
    footer(d); return im

@slide
def d013():
    im, d = base(); header(d, "60% SPEED"); sub(d, "SAME IDEA, REVENUE PER MONTH · ILLUSTRATION FROM THE MODEL")
    P, T = 4500.0, 15.0
    x0, y0, x1, y1 = 300, 290, 1640, 870; vmax = 5000
    X = lambda m: x0 + (x1 - x0) * m / 36; Y = lambda v: y1 - (y1 - y0) * v / vmax
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    for m in (0, 12, 24, 36):
        ctext(d, (X(m), y1 + 32), f"MONTH {m}", 26, INK, "reg")
    for sp, col, lab in ((1.0, RED, "FULL-TIME"), (0.6, GREEN, "AFTER WORK (60%)")):
        pts = [(X(m), Y(P * (1 - np.exp(-sp * m / T)))) for m in range(37)]
        d.line(pts, fill=col, width=9, joint="curve")
        ctext(d, (pts[-1][0] - 10, pts[-1][1] + (-40 if sp == 1.0 else 75)), lab, 32, col, anchor="rm")
    footer(d); return im

@slide
def d014():
    im, d = base(); header(d, "SLOWER, BUT STILL AHEAD"); sub(d, "AFTER FIVE YEARS, SHARE OF RUNS")
    compare(d); footer(d); return im

@slide
def d015():
    im, d = base(); header(d, "THE PLAN")
    lines = ["1  KEEP YOUR DAY JOB WHILE YOU TEST", "2  YOUR PAYCHECK = A ZERO-EQUITY INVESTOR",
             "3  SET AN 18-MONTH KILL SWITCH", "4  QUIT WHEN CUSTOMERS COVER YOUR BILLS"]
    for k, l in enumerate(lines):
        ctext(d, (360, 340 + k * 150), l, 54, INK, anchor="lm")
    footer(d); return im

for name, fn in slides.items():
    fn().save(os.path.join(OUT, f"{name}.png"))
print("rendered", len(slides), "slides;", f"ct alive {ct_alive:.1f} sb full {sb_full:.1f} cash {sb_cash:.0f} kill {sb_kill:.1f} kill_cash {kill_cash:.0f} ratio {ratio:.2f}")
