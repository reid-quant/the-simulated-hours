# Episode 08 · Why People Refuse to Walk Away From Bad Investments

**You own this:** waiting to get back to even feels like patience, but the money you already lost is gone either way.

20,000 ten-year paths of one $50,000 position that has just gone bad. About 30% are real turnarounds and 70% slowly bleed out, and nobody knows which one they hold. The **holder** waits the whole decade and never sells. The **cutter** follows a rule written on day one: sell if it falls 25%, or if it is still below $50,000 after two years, and move the cash into an index growing a steady 8% a year.

## Run it

```
pip install -r requirements.txt && python sim.py
```

The random seed is fixed (`SEED = 2026`), so you get the same numbers as the video. A run takes a few seconds. `results.txt` holds the full output of `python sim.py`.

To redraw the data slides from the video (1920x1080 PNGs) from the same run:

```
python slides.py sim.py slides
```

The slides use Montserrat ExtraBold if it is installed and fall back to DejaVu Sans, then Pillow's default font.

## Hero numbers (run 12 Dec 2026)

| # | Result | Value |
|---|---|---|
| 1 | Holder's median after ten years | **$20K**, with **72%** still below $50K |
| 2 | Cutter's median after ten years | **$72K**, about $50K more |
| 3 | Who came out ahead | cutter **75%** · holder 11% · same result 13% (the cutter's rule never fired) |
| 4 | A cutter who sold at a 25% loss | $37,500 at 8% for 8 years grows to about $69K |
| 5 | Stress test: an index with normal market swings (16% a year) | cutter median $65K, still ahead 73% of the time |
| 6 | Honesty check: a holder who sells the first time it is back to even | that holder wins (median $111K, ahead 78.5%); the video's holder is the one who never lets go |

## Inputs

| Input | Value | Status |
|---|---|---|
| Starting position | $50,000 | ASSUMED |
| Share of turnarounds | 30% | GUESS |
| Turnaround drift / bleed-out drift | +12% / −8% a year, both with 35% volatility, monthly | GUESS |
| Cutter's rule | sell at −25%, or if still below $50K after 24 months | ASSUMED |
| Index | steady 8% a year (main run); 8% with 16% volatility (check) | ASSUMED |
| Holder | holds all ten years, never sells | ASSUMED (the video's holder) |

All guesses were set once, before looking at the results.

## Studies and data in the video

- Arkes, H. R. & Blumer, C. (1985). The Psychology of Sunk Cost. *Organizational Behavior and Human Decision Processes*.
- Kahneman, D. & Tversky, A. (1979). Prospect Theory. *Econometrica*.
- Staw, B. M. (1976). Knee-Deep in the Big Muddy: A Study of Escalating Commitment to a Chosen Course of Action. *Organizational Behavior and Human Performance*.

## What it can't see

Every bad position is one of only two kinds, with fixed drifts, and the 30/70 split is a guess. The answer depends on how the holder behaves: a holder who sells at the first break-even comes out ahead in this model. No taxes, fees or dividends. Cars and jobs (also in the video) are not simulated.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
