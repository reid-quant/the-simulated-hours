# Episode 04 · GTA 6 Made $3.79 Billion in a Day. Should You Buy the Stock?

**You own this:** if your whole class, office or group chat is talking about one game this week, you are Sam: $10,000 into the company that made it on launch week, against the same $10,000 in the index fund you already own.

On 19 November 2026 Take-Two reported $3.79 billion of day-one retail sales for GTA 6, a record for any entertainment launch. Its shares closed down 3.67% that day. The model asks one question: if you buy the company behind a record-breaking launch (a game, a film or a console) at the close on launch day and hold it for 12 months, how does that do against the same money in an S&P 500 fund? It takes every such launch I could source since 2005 (34 of them) and replays them 10,000 times.

The twist: the launch stock beats the fund about six times in ten, and the typical run still ends level. The wins are ordinary and the losses are not.

## Run it

```
pip install -r requirements.txt && python sim.py
```

The random seed is fixed (`SEED = 22112026`), so you get the same numbers as the video. A run takes a few seconds and prints the hero numbers, the dial, the stress tests and the checks against the real record.

## Hero numbers (run 22 Nov 2026, 10,000 runs)

| # | Result | Value |
|---|---|---|
| 1 | Share beats the index fund after 12 months | **60 in 100** (real record: 20 of 34 launches) |
| 2 | Sam's $10,000 in the typical run | shares **$11,315** · fund **$11,385** |
| 3 | Down a quarter or more after a year | shares **11 in 100** · fund **4 in 100** |
| 4 | First three months after launch, share trails the market | **18 of 25** measured launches · game makers **10 of 11** |
| 5 | The dial (how much hype was already in the price) | ran hot before launch: **5 of 11** beat the fund · cold: **11 of 14** · dial all hot → **49 in 100** · all cold → **78 in 100** |
| 6 | Take-Two going into GTA 6 | about **23 points behind the market** over the year before launch: cold |
| 7 | Break it on purpose | every guess nudged by up to half, launches dropped at random → **52 to 67** · measured launches only → **66** · the two disasters deleted → **63** · game makers only → **60**, with down-a-quarter-or-more at **20 in 100** |

`results.txt` holds the full output of `python sim.py`.

## How it works

Each run picks one of the 34 real launches and replays its year: the company's share and the index fund together, each wobbled a little. Sam's $10,000 goes into the share; the same $10,000 goes into the fund. For the dial, the model splits the 25 launches with daily prices into "hot" (the share beat the market by more than 10 points in the year before launch) and "cold", and sets how often a run draws from each. The exact numbers bend when you change the guesses. The shape does not: in every version the typical year lands close to the fund, and the range of outcomes is far wider.

## Inputs

| Input | Value | Status |
|---|---|---|
| Take-Two close on launch day | $208.65 on 19 Nov 2026 (−3.67%) | SOURCED: stockanalysis.com price history |
| Take-Two close, Sam's price | $210.00 on 20 Nov 2026 | SOURCED: stockanalysis.com, Yahoo Finance |
| Take-Two one-year change | −10.8% | SOURCED: investing.com, 22 Nov 2026 |
| S&P 500 one-year change | about +12% | ASSUMED to the point (A1); one source says 12.3% |
| 25 launches, 2005 to 2016 | run-up before launch, first three months, 12-month return for the share and for SPY | SOURCED: measured from daily adjusted closes (flag `D` in `sim.py`) |
| 9 launches, 2017 to 2025 | 12-month return for the share and the fund | FROM MEMORY and news reports (flag `M` in `sim.py`), still to verify |
| Wobble on each replayed year | 6 points for the share, 2 for the fund | ASSUMED (A2) |
| "Hot" cut-off | share more than 10 points ahead of the market in the year before launch | ASSUMED (A3) |
| The list itself | record-setting games, films and console launches since 2005 whose owner was listed | A judgment call |

Still to verify (flag `M`): Nintendo Switch, Infinity War, Red Dead Redemption 2, Avengers: Endgame, Xbox Series X, PlayStation 5, Cyberpunk 2077, Avatar 2 and Nintendo Switch 2. Dropping all nine moves the headline from 60 to 66 in 100.

Main sources: Take-Two's 20 Nov 2026 release on day-one sales (via Deadline and Motley Fool); daily adjusted closes for each company and SPY up to November 2017; Cyberpunk 2077 pre-orders and delisting (XTB, AFP, December 2020).

## What it can't see

Anything inside this launch: whether the game is good, whether it ships with bugs, when GTA Online arrives or what it will earn, or what Take-Two is worth. The $3.79 billion is what shoppers paid, before stores and console makers take their cut. The test covers one year only, with no taxes or trading costs. Thirty-four launches is a tiny pile, and I chose the list myself; companies that were bought or delisted are missing, which flatters the record. The hot-and-cold dial rests on 25 launches and the link is weak (correlation −0.18). And when the same count was wound back in time, it shrugged at GTA V in 2013 (8 of 15), which went on to win, and was more confident at Cyberpunk 2077 in 2020 (20 of 31), which lost about half.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
