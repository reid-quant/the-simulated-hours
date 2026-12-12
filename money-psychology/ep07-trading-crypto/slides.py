"""Code-drawn slides for 'Why Your Brain Is Wired to Lose at Trading and Crypto'.
Renders the D slides and the Channel End Card at 1920x1080 from sim.py (fixed seed),
plus stamp(): puts a TRAP N / research-credit header on a generated still.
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
IW, AW, FW, PUT = ns["index_w"], ns["active_w"], ns["firewall_w"], ns["PUT_IN"]
m_idx, m_act, m_fw = med(IW), med(AW), med(FW)
p_lost = float((AW < PUT).mean()); p_beat = float((AW > IW).mean()); p_dbl = float((AW >= 2 * IW).mean())
ratio = m_fw / m_act

def money(v):
    return f"${v/1e3:,.0f}K"
def pct(v):
    return f"{v*100:.0f}%"

def base(dark=False):
    im = Image.new("RGB", (W, H), CHAR if dark else CREAM)
    return im, ImageDraw.Draw(im)
def header(d, text, dark=False, y=70):
    sz = 84
    while d.textlength(text, font=font(sz)) > W - 160: sz -= 4
    d.text((W // 2, y), text, font=font(sz), fill=CREAM if dark else INK, anchor="mt")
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
    slides[fn.__name__.upper().replace("_", "")] = fn
    return fn

@slide
def d001():
    im, d = base(True)
    header(d, f"{pct(p_lost)} ENDED WITH LESS", True)
    sub(d, "than they put in, after 10 years of chasing big wins · 20,000 simulated traders", True)
    icon_grid(d, 100, 20, round(p_lost * 100), (260, 300, 1660, 930), RED, "#3A4250")
    footer(d, True); return im

@slide
def d002():
    im, d = base()
    header(d, "20,000 SIMULATED ACCOUNTS")
    sub(d, "same person, same markets, three ways to invest · 10 years")
    lanes = [("LANE 1", "INDEX", "buys the whole market, never trades", GREEN),
             ("LANE 2", "ACTIVE TRADER", "high-volatility bets, real fees", RED),
             ("LANE 3", "90/10 FIREWALL", "90% index, 10% capped fun money", GOLD)]
    for i, (a, b, c, col) in enumerate(lanes):
        y = 330 + i * 210
        d.rounded_rectangle([220, y, 1700, y + 160], radius=24, outline=INK, width=5, fill="#FBF6EA")
        d.rectangle([220, y, 250, y + 160], fill=col)
        ctext(d, (300, y + 50), a, 30, MUTED, anchor="lm")
        ctext(d, (300, y + 105), b, 52, INK, anchor="lm")
        ctext(d, (1000, y + 80), c, 32, INK, "reg", anchor="lm")
    footer(d); return im

@slide
def d003():
    im, d = base()
    header(d, "YOUR OWN MONEY IN")
    ctext(d, (520, 470), "$25,000", 110, INK); ctext(d, (520, 570), "to start", 36, MUTED, "reg")
    ctext(d, (960, 470), "+", 110, MUTED)
    ctext(d, (1400, 470), "$400", 110, INK); ctext(d, (1400, 570), "a month × 120 months", 36, MUTED, "reg")
    d.line([360, 680, 1560, 680], fill=INK, width=5)
    ctext(d, (960, 800), f"= ${PUT:,.0f}", 140, GOLD)
    footer(d); return im

def lane_bars(title, items, dark=False, subline=None):
    im, d = base(dark)
    header(d, title, dark)
    if subline: sub(d, subline, dark)
    vmax = max(v for _, v, _ in items) * 1.15
    n = len(items); bw = 300; gap = (1400 - n * bw) / max(n - 1, 1) if n > 1 else 0
    x = 960 - (n * bw + (n - 1) * gap) / 2; y0, y1 = 920, 330
    put_y = y0 - (y0 - y1) * PUT / vmax
    for lab, v, col in items:
        top = y0 - (y0 - y1) * v / vmax
        d.rectangle([x, top, x + bw, y0], fill=col, outline=INK, width=4)
        ctext(d, (x + bw / 2, top - 45), money(v), 58, CREAM if dark else INK)
        ctext(d, (x + bw / 2, y0 + 50), lab, 34, CREAM if dark else INK)
        x += bw + gap
    d.line([200, put_y, 1720, put_y], fill=MUTED, width=4)
    ctext(d, (1730, put_y), f"PUT IN ${PUT/1e3:.0f}K", 26, MUTED, anchor="lm")
    footer(d, dark); return im

@slide
def d004():
    return lane_bars("AFTER 10 YEARS (MEDIAN)", [("INDEX", m_idx, GREEN)])
@slide
def d004b():
    return lane_bars("AFTER 10 YEARS (MEDIAN)", [("INDEX", m_idx, GREEN), ("ACTIVE TRADER", m_act, RED)])

@slide
def d005():
    im, d = base(True)
    header(d, "THE ACTIVE TRADERS", True)
    sub(d, "20,000 simulated 10-year accounts", True)
    for i, (v, lab, col) in enumerate([(p_lost, "LOST MONEY", RED), (p_beat, "BEAT THE INDEX", CREAM), (p_dbl, "DOUBLED THE INDEX", GOLD)]):
        x = 420 + i * 540
        ctext(d, (x, 560), pct(v), 170, col)
        ctext(d, (x, 700), lab, 38, CREAM)
    footer(d, True); return im

@slide
def d006():
    im, d = base()
    header(d, "TRADING IS HAZARDOUS TO YOUR WEALTH")
    sub(d, "Barber & Odean, Journal of Finance, 2000 · 66,465 US households, 1991–1996 · net returns a year")
    items = [("MARKET", 17.9, GREEN), ("MOST ACTIVE 20%", 11.4, RED)]
    y0, y1 = 900, 340
    for i, (lab, v, col) in enumerate(items):
        x = 560 + i * 500; top = y0 - (y0 - y1) * v / 20
        d.rectangle([x, top, x + 300, y0], fill=col, outline=INK, width=4)
        ctext(d, (x + 150, top - 45), f"{v}%", 64, INK); ctext(d, (x + 150, y0 + 50), lab, 34, INK)
    ctext(d, (1560, 520), "−6.5", 120, RED); ctext(d, (1560, 620), "points a year", 34, MUTED, "reg")
    footer(d); return im

@slide
def d007():
    im, d = base(True)
    header(d, "BRAZILIAN DAY TRADERS, 300+ DAYS", True)
    sub(d, "Chague, De-Losso & Giovannetti, 'Day Trading for a Living?', 2019 · futures day traders 2013–2015", True)
    ctext(d, (620, 560), "97%", 200, RED); ctext(d, (620, 720), "LOST MONEY", 44, CREAM)
    ctext(d, (1300, 560), "1.1%", 200, GOLD); ctext(d, (1300, 720), "EARNED MORE THAN", 44, CREAM)
    ctext(d, (1300, 780), "MINIMUM WAGE", 44, CREAM)
    footer(d, True); return im

@slide
def d008():
    return lane_bars("AFTER 10 YEARS (MEDIAN)", [("INDEX", m_idx, GREEN), ("90/10", m_fw, GOLD), ("ACTIVE", m_act, RED)])

@slide
def d009():
    im, d = base()
    header(d, "90/10 FIREWALL vs FULL-TIME TRADER")
    ctext(d, (960, 520), f"{ratio:.1f}×", 260, GOLD)
    ctext(d, (960, 720), "richer at the median after 10 years", 44, INK, "reg")
    footer(d); return im

@slide
def d010():
    return lane_bars("THE BORING ACCOUNT", [("PUT IN", PUT, GREY), ("AFTER 10 YEARS", m_idx, GREEN)],
                     subline="median of 20,000 runs")

@slide
def end():  # superseded: videos now end on the shared drawn subscribe card (~/shared/endcard_1080.png)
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
    print("rendered", len(slides))
    print(dict(idx=m_idx, act=m_act, fw=m_fw, lost=p_lost, beat=p_beat, dbl=p_dbl, ratio=ratio))
