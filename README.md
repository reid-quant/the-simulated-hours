# The Simulated Hours

The code behind each simulation video on the channel. Every video gets its own folder under `episodes/` with the model, its data, its results and a README on how to run it and how much to trust it.

| # | Folder | Video | What it simulates |
|---|---|---|---|
| 01 | [`episodes/ep01-dotcom-crash/`](episodes/ep01-dotcom-crash/) | *Why This Stock Crash Won't Look Like 2000* | The next three years for US shares, run 20,000 times from the 20 November 2026 close, with one dial for how much expensive prices drag on what follows. Odds, not a forecast and not financial advice. |
| 02 | [`episodes/ep02-rent-vs-buy/`](episodes/ep02-rent-vs-buy/) | *Why Renting Beats Buying (I Simulated It 20,000 Times)* | Renting and investing the difference versus buying the typical US house, over ten years, replayed 20,000 times from real US years 1976–2022. Odds, not a forecast and not financial advice. |
| 03 | [`episodes/ep03-nvidia-hardware-kings/`](episodes/ep03-nvidia-hardware-kings/) | *Nvidia Lost Half Its Value. I Replayed 100 Years of Crashes.* | How long Nvidia takes to get back to its October 2026 record, from 14 real cases since 1929 of a hardware leader falling 40% or more, replayed 20,000 times. Odds, not a forecast and not financial advice. |
| 04 | [`episodes/ep04-ai-spending-trap/`](episodes/ep04-ai-spending-trap/) | *$730 Billion on AI. Who Pays If It Doesn't Pay Back?* | Whether AI revenue ever covers the yearly cost of the data centers four companies are buying, 2026 to 2030, played out 20,000 times. Odds, not a forecast and not financial advice. |
| 05 | [`episodes/ep05-gta6-launch-stock/`](episodes/ep05-gta6-launch-stock/) | *GTA 6 Made $3.79 Billion in a Day. Should You Buy the Stock?* | Buying the company behind a record-breaking launch on launch day and holding a year, against an S&P 500 fund: 34 real launches since 2005, replayed 10,000 times. Odds, not a forecast and not financial advice. |
| 06 | [`episodes/ep06-car-cost/`](episodes/ep06-car-cost/) | *How One $50,000 Car Costs You $400,000* | Three drivers from 25 to 65 (new car every five years, lease forever, used car until it dies) with the same car money, investing whatever the car doesn't eat, replayed 20,000 times from real US years 1976–2022. Odds, not a forecast and not financial advice. |
| 07 | [`episodes/ep07-college-worth-it/`](episodes/ep07-college-worth-it/) | *Is College Still Worth It? (Simulated Across 50 Careers)* | One 18-year-old in two lives (a $120,000 degree, or work from 18) across 25 degree careers and 25 no-degree careers, take-home pay from 18 to 65, played out 20,000 times. Odds, not a forecast and not financial advice. |
| 08 | [`episodes/ep08-mortgage-payoff/`](episodes/ep08-mortgage-payoff/) | *Never Pay Off Your Mortgage Early? We Ran the Math.* | Two neighbors with the same $400,000 mortgage and the same spare $500 a month: one pays the loan down, one invests it, over 30 years, replayed 20,000 times from real US months 1926–2022, with the mortgage rate where the answer flips. Odds, not a forecast and not financial advice. |
| 09 | [`episodes/ep09-sp500-concentration/`](episodes/ep09-sp500-concentration/) | *Your S&P 500 Index Fund Isn't Diversified Anymore* | $100,000 in a size-weighted index fund versus the same companies in equal shares, over the ten years after the three most top-heavy markets on record (1929, 1973, 2000), reshuffled 20,000 times. Odds, not a forecast and not financial advice. |
| 10 | [`episodes/ep10-four-percent-rule/`](episodes/ep10-four-percent-rule/) | *The 4% Retirement Rule Breaks in 2026 (Simulated 50,000 Times)* | A retiree with $1,000,000 taking 3%, 4% or 5% a year for 30 years, replayed 50,000 times from real US years 1926–2022, then started from today's stock prices and bond yields, with health costs that outrun inflation and a crash in the first five years. Odds, not a forecast and not financial advice. |

## Run it

You need Python 3. Each episode folder runs the same way:

```
cd episodes/ep01-dotcom-crash
pip install -r requirements.txt && python sim.py
```

Add `v` (`python sim.py v`) to print every stress test from the video.

Random seeds are fixed, so you get the same numbers as the video.

These are simple models with labelled guesses. They show how a situation behaves; they are not forecasts and they are not financial advice. Change the guesses at the top of each script and see what you get.
