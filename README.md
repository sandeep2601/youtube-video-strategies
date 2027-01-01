# Youtube Video Strategies

A local workbook for YouTube trading-strategy videos: a report on each video, and a backtester for the strategies that can be tested.

- **Strategies**: the video library, with a report, strategy, fact-check and risks for each title
- **Backtest**: test a strategy with its own settings, broker costs and prop-firm rules
- **Optimize**: try many settings on a saved report, see them as a heat map, then test your choice on hidden months
- **Portfolio**: trade several saved reports in one account, with shared money and combined limits
- **Paper trading**: continue a saved report or portfolio on live MetaTrader 5 prices, without placing orders
- **Prop accounts**: simulate two ways of running prop-firm accounts, Golden Bullet and Revolving Door, next to plainer ones
- **Saved runs**: every finished backtest, with charts, trades, Monte Carlo, walk-forward, exports and comparison

Results are studies of past data, not investment advice.

## Set up once

Needs Node.js and Python. It was built and tested with Python 3.14 on Windows.

```bash
npm install
npm run engine:setup
```

## Run

```bash
npm start
```

This starts the backtest engine and the dashboard. Open http://localhost:5173. Ctrl+C stops both.

The engine listens on this computer only and has no login. Add one before moving it to a VPS. Set `ENGINE_URL` to point the dashboard at an engine on another port.

| Command | What it does |
| --- | --- |
| `npm start` | Engine and dashboard together |
| `npm run dev` | Dashboard only; the library works, backtests do not |
| `npm run engine` | Engine only, on port 8010 |
| `npm run engine:test` | Engine tests |
| `npm run build` | Type-check and build the dashboard |

## Backtesting

Strategies that can be tested now: **Revelio Turtle breakout** (S&P 500, Nasdaq 100, gold, silver, Bitcoin), **Markov regime signal** (S&P 500, Bitcoin), **Fair Pricing** (Nasdaq 100, 1-minute bars, MT5), **Percoco crypto scalp** (Bitcoin, 1-minute bars, MT5), **Percoco New York open** (S&P 500 and Ethereum, 1-minute bars, MT5), **JackTrades 4-hour wick** (Nasdaq 100, 1-minute bars, MT5), **Candace Lau ICT scalp** (Nasdaq 100, 1-minute bars, MT5), **Fit Mom Trader range setups** (Nasdaq 100 and gold, 1-minute bars, MT5), **Tori Trades trend-line bounce** (crude oil, 15-minute bars, MT5), **Patrick Nill fair-value zones** (DAX and crude oil, 15-minute bars, MT5) and **Linda Raschke volatility breakout** (S&P 500, Nasdaq 100, DAX, gold and crude oil, 15-minute bars, MT5). New backtests start with $100,000.

**Data.** Yahoo Finance is the default: daily bars go back many years, 1h bars about two years, 5m to 30m bars about two months and 1m bars about one month. MetaTrader 5 works when the terminal is open and logged in on the same Windows computer; how far back it goes depends on the broker and on the terminal's own limit: Tools > Options > Charts > Max bars in chart. The engine only reads prices and contract terms from MT5 and never places orders. Bars are saved in `engine/data`.

**Fills.** The engine moves bar by bar and only sees finished bars and the current open. A gap fills at the open. When one bar touches both an entry and a stop, finer bars decide the order; without them the worse outcome counts.

**Costs.** Broker presets are in `engine/backtester/presets/brokers.json` and prop-firm rules in `propfirms.json`, each with its sources and the date checked. The Quant Tekel costs were read from a live terminal. Every value can be edited in the form. Slippage is always an estimate. Compare the presets with your own account, because brokers change them.

**Prop-firm check.** It tests daily loss, maximum loss, open loss, targets and minimum days, and repeats the challenge from every month. The open-loss limit adds up positions open in the same bar. The Quant Tekel presets apply the 1% limit on open losses from the firm's Terms. Clear that field if the firm confirms it does not apply to you. Monte Carlo leaves out challenge odds when an open-loss limit is set.

**Prop accounts.** Two videos teach how to size evaluations and rotate funded accounts, with no entries to backtest. The page takes its trades from a saved report or from a simple win rate and reward, and runs fees, phases, payouts and replacements over a year. Firm terms are in `engine/backtester/presets/propaccounts.json`, each with its sources, the date checked and what the firm's own rules say about the method. Only closed results count, so real failure odds are higher. `engine/scripts/prop_accounts_check.py` repeats the simulation with separate code. Results stay on the page and are not saved.

**Optimize.** The last fifth of the report is hidden by default, and the search never reads it. The page counts every setting tried and every look at the hidden months, because both make a good result easier to get by luck. A search can hold up to 1,000 combinations, and settings with fewer than 30 trades are not ranked. "Best Sharpe ratio luck alone would give" is an estimate that treats settings as unrelated.

**Portfolio.** Up to eight saved reports run together over the dates they share, each with its own settings, bars and share of the account. Margin and limits cover the whole account: open risk in total and per kind of market, open trades in total and per market, and a daily loss stop. A trade that does not fit under a risk limit is made smaller, or skipped when less than half fits. Every report is also run alone, and once more without limits, so the page shows what sharing and the limits changed. Bars of different lengths share one clock: a trade inside a longer bar is booked when that bar ends. `engine/scripts/portfolio_check.py RUN_ID` replays a single report and compares every trade with the original. Portfolios are saved in `engine/data/portfolios`.

**Paper trading.** A session takes a saved report or portfolio and runs the same strategy code on live MT5 prices. Nothing in the engine can send an order, and a test checks that. Every completed bar is saved once and never changed, and the bars are replayed from the session's start whenever a new one arrives. So a session catches up by itself after the app, MT5 or the computer was off. Recorded fills have to come out the same in every replay; if a strategy's code was changed in between, the session ends and keeps its record. Each fill is also compared with the first real broker quote that reached its price. The bar in progress is shown but not recorded. Limits: signals count when a bar is complete, early closes are not known in advance, and real orders would arrive a little later. `engine/scripts/paper_check.py RUN_ID` starts a report 15 days ago and compares every fill with a backtest. Sessions are saved in `engine/data/paper`.

**News dates.** Fair Pricing uses the jobs, CPI and PPI release dates in `engine/backtester/presets/us_news.json`, from the U.S. Bureau of Labor Statistics. They cover 2022 to 2027; add new dates there. Check the 2027 dates now and then, because schedules can change.

**Saved runs** live in `engine/data/runs`. Copy that folder to back them up; Git ignores it.

### Add a strategy

1. Create a class in `engine/backtester/strategies/`, using `turtle.py` as the pattern. Its parameters become the form.
2. Add it to `STRATEGIES` in `engine/backtester/strategies/__init__.py`.
3. Add tests with trades calculated by hand in `engine/tests/`.

## Add more videos

1. Paste a new title in the left-menu form. It appears immediately as awaiting analysis.
2. After a video is analyzed, add a full entry to `src/data/videos.ts`.

Titles already loaded:

- `Growing a $2k Account to $65,662.04 in 30 Days (My Day Trading Strategy)`
- `Once you master this strategy, trading becomes EASY`
- `I Finally Reveal My Most EFFECTIVE Day Trading Strategy`
- `How I Use Liquidity Sweeps, Order Blocks and FVGs For PERFECT Entries`
- `I Re-Created A Quant Trading Strategy With Claude Code (Insanely Cool)`
- `my trading strategy is boring, but it made me $100,000 in 2 months`
- `STEAL The 1-Minute Strategy That Made Him $1.8M+ (Works EVERY Session)`
- `He turned $400 into $200M, so I stole his Strategy`
- `12x CHAMPION Reveals His “3-TOUCH” Strategy That Won Robbins Cup (Step-by-Step)`
- `The Woman Who Beat 99.6% Of Wall St: OrderFlow Is Noise! THIS Is 90% Of The Game!`
- `I interviewed EVERY prop firm millionaire. Here’s exactly how they did it.`
- `#1 Prop Firm Scalper: ICT Trader Who Made $2.5+ Million With A 40% WIN Rate`
- `$280 to $500K Day Trader Reveals His Small Cap Trading Strategy`
- `This 9EMA Strategy is Boring, But It Makes Me $27,997/Month`
- `Trading WORLD CHAMPION Reveals the Orderflow Strategy That Won the Robbins Cup (Step-by-Step)`
- `100% Pass: My Foolproof Method To GUARANTEE Passing Prop Challenges`
- `This Stupid Simple 1 Hour Strategy Made Me $302,480`
