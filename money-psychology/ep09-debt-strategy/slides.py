"""Code-drawn slides for 'Why the "Wrong" Debt Strategy Actually Works Better'.
Renders the D slides and the end card at 1920x1080 from sim.py (fixed seed).
Usage: python3 slides.py <sim.py path> <out dir>
       python3 slides.py --stamp <in.png> "<HEADER>" <out.png>
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
CREAM, INK, CHAR = "#F3ECDC", "#141414", "#14181F"
GREEN, RED, GOLD, MUTED, GREY, BLUE = "#1FA855", "#D92626", "#EAB308", "#8A8270", "#B9AF98", "#3B5B8C"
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
    d = ImageDraw.Draw(im); f = font(60)
    x0, y0, x1, y1 = d.textbbox((W // 2, 56), text, font=f, anchor="mt")
    d.rounded_rectangle([x0 - 34, y0 - 20, x1 + 34, y1 + 20], radius=14, fill=CREAM, outline=INK, width=5)
    d.text((W // 2, 56), text, font=f, fill=INK, anchor="mt")
    im.save(dst)

if len(sys.argv) > 1 and sys.argv[1] == "--stamp":
    stamp(sys.argv[2], sys.argv[3], sys.argv[4]); sys.exit()

SIM, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
ns = {"__name__": "sim"}
exec(open(SIM).read(), ns)
AV, SN = ns["schedule"](ns["AVALANCHE"]), ns["schedule"](ns["SNOWBALL"])
SPEND = ns["schedule"](ns["SNOWBALL"], roll_freed=False)
WIDE = [("Student loan", 5000.0, 0.04), ("Payday/card", 10000.0, 0.35)]
WA = ns["schedule"]([1, 0], budget=850.0, debts=WIDE); WS = ns["schedule"]([0, 1], budget=850.0, debts=WIDE)
rng = np.random.default_rng(ns["SEED"])
FA = ns["finish_rate"](AV, rng); FS = ns["finish_rate"](SN, rng)
DEBTS = ns["DEBTS"]
gap = SN["interest"] - AV["interest"]
usd = lambda v: f"${v:,.0f}"

def base(dark=False):
    im = Image.new("RGB", (W, H), CHAR if dark else CREAM)
    return im, ImageDraw.Draw(im)
def header(d, text, dark=False):
    d.text((W // 2, 70), text, font=font(84), fill=CREAM if dark else INK, anchor="mt")
def sub(d, text, dark=False):
    d.text((W // 2, 205), text, font=font(32, "reg"), fill="#9AA3B2" if dark else MUTED, anchor="mm")
def footer(d, text="MODEL · NOT FINANCIAL ADVICE", dark=False):
    d.text((W // 2, H - 48), text, font=font(24, "reg"), fill="#7C8594" if dark else MUTED, anchor="mb")
def ct(d, xy, text, size, fill, kind="bold", anchor="mm"):
    d.text(xy, text, font=font(size, kind), fill=fill, anchor=anchor)
def bars(d, items, vmax, box, fmt=usd, bw=320):
    x0, y0, x1, y1 = box; n = len(items); g = (x1 - x0 - n * bw) / (n + 1)
    for j, (lab, val, col) in enumerate(items):
        bx = x0 + g + j * (bw + g); top = y1 - (y1 - y0) * val / vmax
        d.rectangle([bx, top, bx + bw, y1], fill=col); ct(d, (bx + bw / 2, top - 50), fmt(val), 64, col)
        ct(d, (bx + bw / 2, y1 + 50), lab, 34, INK)
    d.line([x0, y1, x1, y1], fill=INK, width=5)
def person(d, cx, cy, s, color):
    r = s * 0.22
    d.ellipse([cx - r, cy - s * 0.5, cx + r, cy - s * 0.5 + 2 * r], fill=color)
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.02, cx + s * 0.32, cy + s * 0.5], radius=int(s * 0.18), fill=color)

slides = {}
def slide(fn):
    slides[fn.__name__.upper()] = fn; return fn

@slide
def d01():
    im, d = base(); header(d, "20,000 BORROWERS"); sub(d, "PER STRATEGY · SAME DEBTS · SAME $850 A MONTH")
    x0, y0, cw, ch = 260, 270, 1400, 640
    for i in range(20000):
        r, c = divmod(i, 200); x = x0 + c * cw / 200; y = y0 + r * ch / 100
        d.rectangle([x, y, x + 3, y + 3], fill="#A89F88")
    footer(d); return im

def card_row(d, order, y, hi_first=True):
    x0 = 230
    for j, i in enumerate(order):
        name, b, r = DEBTS[i]; x = x0 + j * 380
        col = GOLD if (j == 0 and hi_first) else "#E4D9C0"
        d.rounded_rectangle([x, y, x + 330, y + 200], radius=22, fill=col, outline=INK, width=5)
        ct(d, (x + 165, y + 70), usd(b), 54, INK); ct(d, (x + 165, y + 145), f"{r*100:.0f}% APR", 36, INK, "reg")
        if j < 3: ct(d, (x + 355, y + 100), "›", 70, MUTED)

@slide
def d02():
    im, d = base(); header(d, "$24,000 · 4 DEBTS"); sub(d, "MINIMUMS: 2% OF BALANCE, $25 FLOOR · $850 A MONTH IN TOTAL")
    card_row(d, [0, 1, 2, 3], 440, hi_first=False); footer(d); return im

@slide
def d03():
    im, d = base(); header(d, "TWO ORDERS"); sub(d, "EXTRA MONEY GOES TO THE GOLD DEBT FIRST, THEN DOWN THE LINE")
    ct(d, (W // 2, 300), "AVALANCHE · HIGHEST RATE FIRST", 38, INK); card_row(d, ns["AVALANCHE"], 340)
    ct(d, (W // 2, 620), "SNOWBALL · SMALLEST BALANCE FIRST", 38, INK); card_row(d, ns["SNOWBALL"], 660)
    footer(d); return im

def month_axis(d, box, vmax, yfmt, ticks):
    x0, y0, x1, y1 = box
    X = lambda m: x0 + (x1 - x0) * m / 40; Y = lambda v: y1 - (y1 - y0) * v / vmax
    for t in ticks:
        d.line([x0, Y(t), x1, Y(t)], fill=GRID, width=2); ct(d, (x0 - 18, Y(t)), yfmt(t), 26, INK, "reg", "rm")
    d.line([x0, y1, x1, y1], fill=INK, width=4)
    for m in (0, 10, 20, 30, 40):
        ct(d, (X(m), y1 + 30), f"MONTH {m}", 26, INK, "reg")
    return X, Y

@slide
def d04():
    im, d = base(); header(d, "BOTH DONE IN 39 MONTHS"); sub(d, "TOTAL BALANCE LEFT")
    X, Y = month_axis(d, (300, 290, 1660, 870), 25000, lambda v: f"${v/1000:.0f}K", (5000, 10000, 15000, 20000, 25000))
    for p, col, w in ((AV, BLUE, 12), (SN, GOLD, 6)):
        tot = p["history"].sum(1); d.line([(X(m), Y(v)) for m, v in enumerate(tot)], fill=col, width=w, joint="curve")
    ct(d, (1300, 330), "AVALANCHE", 40, BLUE, anchor="lm"); ct(d, (1300, 390), "SNOWBALL", 40, GOLD, anchor="lm")
    footer(d); return im

@slide
def d05():
    im, d = base(); header(d, f"+{usd(gap)} INTEREST"); sub(d, f"TOTAL INTEREST PAID · ABOUT ${gap / SN['months']:.0f} A MONTH MORE FOR SNOWBALL")
    bars(d, [("AVALANCHE", AV["interest"], BLUE), ("SNOWBALL", SN["interest"], GOLD)], 11000, (460, 320, 1460, 880), bw=360)
    footer(d); return im

@slide
def d06():
    im, d = base(); header(d, f"FIRST ZERO: MONTH {min(AV['closed_at'])} VS {min(SN['closed_at'])}"); sub(d, "MONTH EACH ACCOUNT HITS ZERO")
    x0, x1 = 300, 1660; X = lambda m: x0 + (x1 - x0) * m / 40
    for row, (lab, p, col) in enumerate((("AVALANCHE", AV, BLUE), ("SNOWBALL", SN, GOLD))):
        y = 430 + row * 260
        ct(d, (x0, y - 90), lab, 40, col, anchor="lm"); d.line([x0, y, x1, y], fill=INK, width=5)
        first = min(p["closed_at"])
        d.rectangle([x0, y - 12, X(first), y + 12], fill=RED if p is AV else GREEN)
        for c in p["closed_at"]:
            d.ellipse([X(c) - 26, y - 26, X(c) + 26, y + 26], fill=col, outline=INK, width=4)
        ct(d, (X(first), y + 60), f"M{first}", 34, INK)
    footer(d); return im

@slide
def d07():
    im, d = base(); header(d, f"{FA*100:.0f}% VS {FS*100:.0f}% FINISH"); sub(d, "SHARE OF 20,000 BORROWERS WHO REACHED $0 · QUIT RISK = MODEL ASSUMPTION")
    bars(d, [("AVALANCHE", FA * 100, BLUE), ("SNOWBALL", FS * 100, GOLD)], 100, (460, 320, 1460, 880), fmt=lambda v: f"{v:.0f}%", bw=360)
    footer(d); return im

@slide
def d08():
    im, d = base(); header(d, "QUIT RISK FALLS"); sub(d, "MONTHLY CHANCE OF GIVING UP IN YEAR ONE, BY ACCOUNTS CLOSED · MODEL ASSUMPTION")
    m = ns["CLOSED_MULT"]; b = ns["BASE_QUIT_Y1"] * 100
    bars(d, [(f"{k} CLOSED", b * m[k], RED if k == 0 else GREEN) for k in range(4)], 3.6, (260, 330, 1660, 880),
         fmt=lambda v: f"{v:.1f}%", bw=240)
    footer(d); return im

@slide
def d09():
    im, d = base(); header(d, "BILLS STILL OPEN"); sub(d, "NUMBER OF ACCOUNTS WITH A MINIMUM PAYMENT DUE")
    X, Y = month_axis(d, (300, 290, 1660, 870), 4.4, lambda v: f"{v:.0f}", (1, 2, 3, 4))
    for p, col, off in ((AV, BLUE, -6), (SN, GOLD, 6)):
        pts = []
        for m in range(0, p["months"] + 1):
            n = sum(1 for c in p["closed_at"] if c > m)
            pts += [(X(m), Y(n) + off), (X(m + 1), Y(n) + off)]
        d.line(pts, fill=col, width=10)
    ct(d, (1300, 330), "AVALANCHE", 40, BLUE, anchor="lm"); ct(d, (1300, 390), "SNOWBALL", 40, GOLD, anchor="lm")
    footer(d); return im

@slide
def d10():
    im, d = base(); header(d, f"+{usd(WS['interest'] - WA['interest'])} FOR SNOWBALL"); sub(d, "$5K AT 4% + $10K AT 35% · $850 A MONTH · TOTAL INTEREST")
    bars(d, [("AVALANCHE", WA["interest"], BLUE), ("SNOWBALL", WS["interest"], RED)], 6500, (460, 320, 1460, 880), bw=360)
    footer(d); return im

@slide
def d11():
    im, d = base(); header(d, f"{SN['months']} → {SPEND['months']} MONTHS"); sub(d, "MONTHS TO DEBT-FREE")
    bars(d, [("ROLL FREED MINIMUMS", SN["months"], GREEN), ("SPEND THEM", SPEND["months"], RED)], 60, (360, 320, 1560, 880),
         fmt=lambda v: f"{v:.0f} MO", bw=400)
    footer(d); return im

@slide
def d12():
    im, d = base(True); header(d, "THE TRADE", True)
    ct(d, (560, 500), f"+{usd(gap)}", 120, GOLD); ct(d, (560, 620), "EXTRA INTEREST", 40, CREAM)
    ct(d, (1360, 500), f"+{(FS / FA - 1) * 100:.0f}%", 120, GREEN); ct(d, (1360, 620), "MORE FINISHERS", 40, CREAM)
    footer(d, dark=True); return im

@slide
def end():
    im = Image.new("RGB", (W, H), "#12161C"); d = ImageDraw.Draw(im)
    sz = 76
    while max(d.textbbox((112, 0), t, font=font(sz))[2] for t in ("THANKS FOR", "NEXT TIME")) > 780: sz -= 2
    f = font(sz); y = 330
    for t, c in (("THANKS FOR", "#F3F4F6"), ("WATCHING", "#F3F4F6"), ("SEE YOU", "#FACC15"), ("NEXT TIME", "#FACC15")):
        d.text((112, y), t, font=f, fill=c); y += int(sz * 1.26)
    d.text((112, y + 40), "LIKE, SHARE, SUBSCRIBE", font=font(34), fill="#F3F4F6")
    d.text((112, H - 70), "MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE", font=font(20, "reg"), fill="#64748B")
    return im

if __name__ == "__main__":
    for name, fn in slides.items():
        fn().save(os.path.join(OUT, f"{name}.png"))
    print("rendered", len(slides), dict(gap=round(gap), fa=FA, fs=FS, first=(min(AV['closed_at']), min(SN['closed_at'])), spend=SPEND['months']))
