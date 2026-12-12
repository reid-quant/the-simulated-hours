# Episode 07 · Is College Still Worth It? (Simulated Across 50 Careers)

**You own this:** if you, your kid or your little brother is about to sign for college, this is an $1,820-a-month bet for ten years, and whether it pays comes down to two things that happen after you enrol.

One 18-year-old lives two lives, 20,000 times. In one she enrols in a four-year degree, borrows $120,000 and earns nothing for four years, then tries to land one of 25 degree careers. In the other she starts work at 18 in one of 25 trades and no-degree careers. Each run draws both careers, her luck, whether she finishes, whether she lands a job that needs the degree, and whether she finishes an apprenticeship. Then it adds up take-home pay (after federal income tax, payroll tax and loan payments) from 18 to 65, in today's dollars.

## Run it

```
pip install -r requirements.txt && python sim.py
```

`python sim.py v` also prints every stress test from the video. The random seed is fixed (`SEED = 20261122`), so you get the same numbers as the video. A full run takes under a minute. There are no data files: every input is at the top of `sim.py`.

## Hero numbers (run 22 Nov 2026)

| # | Result | Value |
|---|---|---|
| 1 | Enrolling finishes ahead of the no-degree life | **47 of 100** lifetimes. Typical gap **−$72K**, average **+$419K** |
| 2 | Finishes and lands a degree-level job (47 of 100 who enrol) | ahead in **81 of 100**, typically **+$990K** |
| 3 | Finishes but stays in a job that didn't need it (21 of 100) | ahead in 44 of 100, typically −$114K |
| 4 | Starts but doesn't finish (33 of 100) | ahead in **0 of 100**, typically −$154K |
| 5 | The loan | $120K borrowed → $147K owed at graduation → **$1,820 a month** for ten years |
| 6 | The hole | four-year head start worth $112K; graduates who land the job are $137K behind at 28 and level at 37 |
| 7 | Price and interest | free degree → **51** · loan at 14% → 45 |
| 8 | Finishing | 8 in 10 finish → **56** · everyone finishes and lands the job → **80** |
| 9 | 625 head-to-heads, no luck | the graduate who lands the job wins **522** |
| 10 | AI pay cut of 15% / 30% / 50% in exposed careers | **45 / 42 / 38** |
| 11 | Other stress tests | trades stop at 60 → 49 · money grows 5% a year → 36 · a half-finished degree worth +10% pay → **67** |

`results.txt` holds the full output of `python sim.py v`.

## How it works

Pay for each career starts below the median and climbs with experience. The same person's luck carries partly across both lives. A graduate who misses a degree-level job earns a bit more than a high-school graduate, and most of them stay there. An apprentice who quits falls back to the average high-school paycheck. Someone who leaves college early carries the debt into the no-degree career, starting late.

## Inputs

| Input | Value | Status |
|---|---|---|
| Pay for the 50 careers | median annual pay, each career | SOURCED: BLS Occupational Outlook Handbook, May 2025 wage data |
| Degree cost | $120,000, all borrowed | SOURCED basis: about four years of College Board's 2025-26 in-state public budget ($30,990). Includes rent and food |
| Loan | 8.4%, 10 years, interest from day one | SOURCED federal rates for 2026-27 (6.52% and 9.07%). ASSUMED private share at 9% and the blend |
| Finishing | 67.1% finish | SOURCED: National Student Clearinghouse, fall 2019 full-time starters. ASSUMED when dropouts leave |
| Landing a degree-level job | 41% of finishers miss at first; 73% of those stay stuck | SOURCED: NY Fed (42.5% underemployed, Q3 2026); Strada / Burning Glass (73%). ASSUMED split by career group |
| Pay when underemployed | high-school median ($50,232) + 25% | SOURCED median: BLS 2025. ASSUMED +25% |
| Apprenticeships | 45% never finish, then earn the high-school median | ASSUMED, shaped on construction apprentices 2012–2023 (40.1% cancelled, 24.8% completed) |
| A half-finished degree | adds nothing to pay | ASSUMED, and the one the result leans on most (BLS raw gap is 10%) |
| Pay over a career | entry share of median, median at 10–14 years, a little above after | ASSUMED |
| Unemployment | under 28: 5.5% graduates, 7.5% others · 28 and over: 2.8% and 4.3% | SOURCED: NY Fed, BLS Education Pays 2025. ASSUMED 7.5% |
| Luck | pay inside a career spreads about ±33%; 60% carries across both lives | ASSUMED |
| Tax | 2026 federal brackets and standard deduction, single filer, plus 7.65% payroll tax | SOURCED: IRS Rev. Proc. 2025-32. No state tax |
| AI exposure of each career | high / medium / low | ASSUMED: my classification |

## What it can't see

National medians only. The 50 careers were picked by me and are drawn with equal odds, not weighted by how many people hold them. The no-degree side is trades and steady no-degree careers, not the average high-school job (against that, college wins about 53 of 100). The full $120,000 is charged to the degree although part of it is rent and food. No scholarships or grants, no pay while studying, no graduate school. Everyone who finishes takes four years. Pay is held at today's level for 47 years, with no recessions. The AI cases are my scenarios, not forecasts. No state tax, pensions, health cover, injury risk or job satisfaction.

---

MODEL · NOT A FORECAST · NOT FINANCIAL ADVICE
