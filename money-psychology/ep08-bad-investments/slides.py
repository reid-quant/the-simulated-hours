"""Code-drawn slides for 'Why People Refuse to Walk Away From Bad Investments'.
Renders the D slides and the end card at 1920x1080 from sim.py (fixed seed),
plus stamp(): puts a REASON / research-credit header on a generated still.
Usage: python3 slides.py <sim.py path> <out dir>
       python3 slides.py --stamp <in.png> "<HEADER>" <out.png>
"""
import sys, os, io, contextlib, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
CREAM, INK, CHAR = "#F3ECDC", "#141414", "#14181F"
GREEN, RED, GOLD, MUTED, GREY = "#1FA855", "#D92626", "#EAB308", "#8A8270", "#B9AF98"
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
spec = importlib.util.spec_from_file_location("sim", SIM)
sim = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(sim)
r = sim.run(0.0)                       # main run: steady 8% index, as the script states
holder = r["variants"]["never"]        # Jesse's choice (12 Dec): the holder sits through the decade
cutter = r["cutter"]
START, N = sim.START, sim.N
med = lambda x: float(np.median(x))
h_med, c_med = med(holder), med(cutter)
under = float((holder < START).mean())
ahead = float((cutter > holder).mean())
rec = r["recover"]
h_ahead_all = float((holder > cutter).mean())
h_ahead_rec = float((holder[rec] > cutter[rec]).mean())
h_ahead_bleed = float((holder[~rec] > cutter[~rec]).mean())

# median value paths, month by month
pos = r["pos"]; T = pos.shape[1]
g = (1 + sim.INDEX_RETURN) ** (1 / 12)
c_path = pos.copy()
sold = r["c_hit"]; m = r["c_m"]
months = np.arange(T)
after = sold[:, None] & (months[None, :] >= m[:, None])
c_path = np.where(after, r["sell_val"][:, None] * g ** (months[None, :] - m[:, None]), pos)
h_path_med = np.median(pos, axis=0)
c_path_med = np.median(c_path, axis=0)


def k(v):
    return f"${v/1e3:.0f}K"


def pct(v):
    return f"{round(v*100):.0f}%"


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
    rr = s * 0.22
    d.ellipse([cx - rr, cy - s * 0.5, cx + rr, cy - s * 0.5 + 2 * rr], fill=color)
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.02, cx + s * 0.32, cy + s * 0.5], radius=int(s * 0.18), fill=color)


def icon_grid(d, n, cols, highlight, box, color_hi, color_lo=GREY):
    x0, y0, x1, y1 = box; rows = math.ceil(n / cols)
    s = min((x1 - x0) / cols, (y1 - y0) / rows)
    gx = x0 + ((x1 - x0) - s * cols) / 2; gy = y0 + ((y1 - y0) - s * rows) / 2
    for i in range(n):
        rw, c = divmod(i, cols)
        person(d, gx + s * c + s / 2, gy + s * rw + s / 2, s * 0.85, color_hi if i < highlight else color_lo)


def bars(d, items, vmax, box, fmt=k, bw=300):
    x0, y0, x1, y1 = box; n = len(items); gap = (x1 - x0 - n * bw) / (n + 1)
    for j, (lab, val, col) in enumerate(items):
        bx = x0 + gap + j * (bw + gap); top = y1 - (y1 - y0) * val / vmax
        d.rectangle([bx, top, bx + bw, y1], fill=col); ctext(d, (bx + bw / 2, top - 50), fmt(val), 66, col)
        ctext(d, (bx + bw / 2, y1 + 50), lab, 36, INK)
    d.line([x0, y1, x1, y1], fill=INK, width=5)


slides = {}


def slide(fn):
    slides[fn.__name__.upper()] = fn; return fn


@slide
def d001():
    im, d = base(); header(d, f"{pct(under)} STILL UNDERWATER"); sub(d, "HOLDERS BELOW $50,000 AFTER TEN YEARS · 20,000 RUNS")
    icon_grid(d, 100, 20, round(under * 100), (300, 270, 1620, 930), RED)
    footer(d); return im


@slide
def d002():
    im, d = base(); header(d, "20,000 TROUBLED POSITIONS"); sub(d, "$50,000 IN · TEN YEARS · NOBODY KNOWS WHICH KIND THEY HOLD")
    x0, x1, y0, y1 = 260, 1660, 300, 420
    xs = x0 + (x1 - x0) * sim.P_RECOVER
    d.rectangle([x0, y0, xs, y1], fill=GREEN); d.rectangle([xs, y0, x1, y1], fill=RED)
    ctext(d, ((x0 + xs) / 2, (y0 + y1) / 2), f"{pct(sim.P_RECOVER)} RECOVER", 44, CREAM)
    ctext(d, ((xs + x1) / 2, (y0 + y1) / 2), f"{pct(1 - sim.P_RECOVER)} SLOWLY BLEED OUT", 44, CREAM)
    for cx, title, lines, col in [(610, "PERSON ONE", ["HOLDS ALL TEN YEARS", "WAITING FOR $50,000"], GREY),
                                  (1310, "PERSON TWO", ["SELLS AT -25%", "OR UNDERWATER AT 2 YEARS", "THEN BUYS AN 8% INDEX"], GREEN)]:
        d.rounded_rectangle([cx - 320, 500, cx + 320, 900], radius=24, outline=col, width=8, fill="#FBF6EA")
        ctext(d, (cx, 570), title, 52, INK)
        for i, t in enumerate(lines):
            ctext(d, (cx, 670 + i * 70), t, 36, INK, "reg")
    footer(d); return im


@slide
def d003():
    im, d = base(); header(d, f"HOLDER: ABOUT {k(h_med)}"); sub(d, f"MEDIAN AFTER TEN YEARS · {pct(under)} STILL BELOW WHERE THEY STARTED")
    bars(d, [("PUT IN", START, GREY), ("HOLDER, YEAR 10", h_med, RED)], 90e3, (460, 320, 1460, 880))
    footer(d); return im


@slide
def d004():
    im, d = base(); header(d, f"CUTTER: ABOUT {k(c_med)}"); sub(d, f"MEDIAN AFTER TEN YEARS · CUTTER AHEAD IN {pct(ahead)} OF RUNS")
    bars(d, [("HOLDER", h_med, RED), ("CUTTER", c_med, GREEN)], 90e3, (460, 320, 1460, 880))
    footer(d); return im


@slide
def d005():
    im, d = base(); header(d, "THE PAINFUL SALE PAYS OFF"); sub(d, "MEDIAN VALUE, MONTH BY MONTH")
    x0, y0, x1, y1 = 260, 290, 1660, 870; vmax = 90e3
    X = lambda t: x0 + (x1 - x0) * t / (T - 1); Y = lambda v: y1 - (y1 - y0) * v / vmax
    for v in range(0, 90001, 10000):
        d.line([x0, Y(v), x1, Y(v)], fill=GRID, width=2)
        ctext(d, (x0 - 20, Y(v)), k(v), 26, MUTED, "reg", "rm")
    for yr in range(0, 11, 2):
        ctext(d, (X(min(yr * 12, T - 1)), y1 + 34), f"YEAR {yr}", 26, MUTED, "reg")
    d.line([x0, Y(START), x1, Y(START)], fill=INK, width=3)
    ctext(d, (x1 + 10, Y(START)), "$50K", 28, INK, "bold", "lm")
    d.line([x0, Y(START * 0.75), x1, Y(START * 0.75)], fill=RED, width=2)
    ctext(d, (x1 + 10, Y(START * 0.75)), "-25%", 28, RED, "bold", "lm")
    d.line([(X(t), Y(v)) for t, v in enumerate(h_path_med)], fill=RED, width=8)
    d.line([(X(t), Y(v)) for t, v in enumerate(c_path_med)], fill=GREEN, width=8)
    ctext(d, (X(T - 1) - 10, Y(h_path_med[-1]) - 40), f"HOLDER {k(h_path_med[-1])}", 38, RED, "bold", "rm")
    ctext(d, (X(T - 1) - 10, Y(c_path_med[-1]) - 40), f"CUTTER {k(c_path_med[-1])}", 38, GREEN, "bold", "rm")
    ctext(d, (X(6), Y(26000)), "CUTTER SELLS AT $37,500, BUYS THE INDEX", 30, INK, "bold", "lm")
    footer(d); return im


@slide
def d006():
    im, d = base(); header(d, "SOMETIMES THE HOLDER WINS"); sub(d, "SHARE OF RUNS WHERE THE HOLDER ENDS AHEAD")
    bars(d, [("ALL RUNS", h_ahead_all, GOLD), ("TURNAROUNDS", h_ahead_rec, GREEN), ("BLEED-OUTS", h_ahead_bleed, RED)],
         0.4, (300, 320, 1620, 880), fmt=pct, bw=300)
    footer(d); return im


@slide
def d007():
    im, d = base(); header(d, f"CUTTING WON {pct(ahead)}"); sub(d, "OF ALL 20,000 TEN-YEAR RUNS")
    icon_grid(d, 100, 20, round(ahead * 100), (300, 270, 1620, 930), GREEN)
    footer(d); return im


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
    print("rendered", len(slides))
    print(dict(h_med=h_med, c_med=c_med, under=under, ahead=ahead, h_all=h_ahead_all, h_rec=h_ahead_rec,
               h_bleed=h_ahead_bleed, h_end=h_path_med[-1], c_end=c_path_med[-1]))
