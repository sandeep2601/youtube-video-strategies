"""Several strategies in one account: shared money, shared clock, combined limits."""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from pydantic import ValidationError

from backtester import portfolio
from backtester.bars import Bars
from backtester.engine import Engine, Instrument, trade_rows
from backtester.fills import EntryOrder
from backtester.portfolio import (
    Limits,
    PortfolioConfig,
    PortfolioEngine,
    Sleeve,
    bar_times,
    correlation,
    deepest_fall,
    shared_dates,
    weekly_returns,
)
from backtester.strategies.base import Strategy
from backtester.strategies.turtle import Turtle

from .test_engine import daily, walk

FLAT = (100, 101, 99, 100)


def minutes(rows, symbol="US500", start="2024-01-02 10:00", tf="1m"):
    step = {"1m": "1min", "5m": "5min", "15m": "15min"}[tf]
    idx = pd.date_range(start, periods=len(rows), freq=step, tz="America/New_York")
    return Bars.from_frame(symbol, tf, pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx, dtype=float))


class Plan(Strategy):
    """Enters by bar number: {bar: order}. Remembers what it saw."""

    params, timeframes, default_timeframe = (), ("1m", "5m", "15m", "1d"), "1m"

    def __init__(self, orders=None, closes=()):
        super().__init__()
        self.orders, self.closes, self.seen, self.fills = orders or {}, closes, [], []

    def on_bar_open(self, ctx, symbol):
        n = ctx.bars(symbol)[1]
        self.seen.append(("open", n, ctx.equity))
        if n in self.orders:
            ctx.enter(self.orders[n])
        if n in self.closes:
            ctx.close(symbol, "timed")

    def on_bar_close(self, ctx, symbol):
        self.seen.append(("close", ctx.bars(symbol)[1], ctx.equity))

    def on_fill(self, ctx, symbol, fill):
        self.fills.append((symbol, fill.kind, fill.tag))


def buy(lots=1, stop=90.0, symbol="US500", **kw):
    return EntryOrder(symbol, 1, "market", lots, stop_level=stop, **kw)


@pytest.fixture
def make(monkeypatch):
    """Build an engine from ready strategy objects: [(strategy, {symbol: bars}, share)]."""

    def build(parts, capital=10_000, inst=None, **kw):
        ready = [p[0] for p in parts]
        monkeypatch.setattr(portfolio, "get_strategy", lambda n: lambda params, tf: ready[int(n)])
        sleeves = [Sleeve(str(n), SimpleNamespace(strategy=str(n), params={}, timeframe="1m"), share, bars,
                          {s: inst or Instrument(s, leverage=1000) for s in bars}, {}) for n, (_, bars, share) in enumerate(parts)]
        days = [d for _, bars, _ in parts for b in bars.values() for d in (b.day[0], b.day[-1])]
        return PortfolioEngine(sleeves, capital=capital, start_day=int(min(days)), end_day=int(max(days)), **kw)

    return build


# ---------------------------------------------------------------- same results as the single-strategy engine
def test_one_strategy_at_full_share_matches_the_plain_engine(make):
    bars = {s: walk(900, seed, symbol=s) for s, seed in (("US500", 1), ("XAUUSD", 2), ("USTEC", 3))}
    inst = Instrument("X", spread=0.05, slippage=0.02, commission_per_lot_side=0.1, swap_long_pct=-4, leverage=20)
    days = dict(start_day=int(bars["US500"].day[200]), end_day=int(bars["US500"].day[-1]))
    plain = Engine(Turtle({}, "1d"), bars, {s: inst for s in bars}, capital=10_000, **days).run()
    e = make([(Turtle({}, "1d"), bars, 1.0)], inst=inst)
    e.start_day = days["start_day"]
    for m in e.markets.values():
        m.first = 200
    shared = e.run()
    # the plain engine names the market after the instrument, which all three share here
    rows = lambda r: [{k: v for k, v in t.items() if k != "symbol"} for t in trade_rows(r.trades)]  # noqa: E731
    assert len(plain.trades) > 20 and rows(plain) == rows(shared)
    assert plain.equity == shared.equity
    assert [v for v in e.results[0]] == pytest.approx([v - 10_000 for v in plain.equity["equity"]])


# ---------------------------------------------------------------- shared money
def test_a_loss_in_one_strategy_shrinks_what_the_other_sees(make):
    a = Plan({1: buy(10)}, closes=(3,))  # buys at 100, sells at 80
    b = Plan()
    falling = [FLAT, (100, 100, 95, 95), (95, 95, 91, 91), (91, 91, 91, 91), FLAT]
    e = make([(a, {"US500": minutes(falling)}, 1.0), (b, {"XAUUSD": minutes([FLAT] * 5, "XAUUSD")}, 0.5)])
    r = e.run()
    assert r.trades[0].net == pytest.approx(-90)
    assert [v for kind, _, v in b.seen if kind == "close"] == pytest.approx([5000, 4975, 4955, 4955, 4955])
    assert e.results[0][-1] == pytest.approx(-90) and e.results[1][-1] == 0
    assert r.stats["final_equity"] == pytest.approx(9910)


def test_margin_belongs_to_the_whole_account(make):
    inst = Instrument("X", leverage=1)
    parts = [(Plan({1: buy(60)}), {"US500": minutes([FLAT] * 4)}, 0.5), (Plan({1: buy(60, symbol="XAUUSD")}), {"XAUUSD": minutes([FLAT] * 4, "XAUUSD")}, 0.5)]
    e = make(parts, inst=inst)  # each needs 6,000 of 10,000
    r = e.run()
    assert [t.symbol for t in r.trades] == ["0:US500"] and e.by_sleeve[1]["MARGIN_REJECTED"] == 1


def test_results_of_the_strategies_add_up_to_the_account(make):
    bars = [{"US500": walk(700, 5, symbol="US500")}, {"XAUUSD": walk(700, 6, symbol="XAUUSD")}]
    inst = Instrument("X", spread=0.1, slippage=0.05, commission_per_lot_side=0.2, swap_long_pct=-5, leverage=20)
    e = make([(Turtle({}, "1d"), bars[0], 0.5), (Turtle({"risk_pct": 2}, "1d"), bars[1], 0.7)], inst=inst)
    r = e.run()
    assert len(r.trades) > 20
    assert np.sum(e.results, axis=0) + 10_000 == pytest.approx(r.equity["equity"])
    for n in range(2):
        assert sum(t.net for t in r.trades if t.symbol.startswith(f"{n}:")) == pytest.approx(e.results[n][-1])


# ---------------------------------------------------------------- shared clock
def test_a_long_bar_is_booked_when_it_ends_and_not_before(make):
    jump = [(100, 150, 100, 150)]  # a 15-minute bar that gains 50
    a = Plan({0: buy(10)})
    b = Plan()
    e = make([(a, {"US500": minutes(jump * 1, tf="15m")}, 1.0), (b, {"XAUUSD": minutes([FLAT] * 17, "XAUUSD")}, 1.0)])
    e.run()
    seen = [v for kind, _, v in b.seen if kind == "close"]
    assert seen[:14] == [10_000] * 14
    assert seen[14:] == pytest.approx([10_500] * 3)  # the 15th minute and the long bar end together


def test_daily_bars_span_the_new_york_trading_day():
    b = daily([FLAT] * 2, start="2024-07-01")  # Monday and Tuesday
    start, end = (pd.to_datetime(x, utc=True).tz_convert("America/New_York") for x in bar_times(b, 0))
    assert [str(x)[:16] for x in start] == ["2024-06-30 17:00", "2024-07-01 17:00"]
    assert [str(x)[:16] for x in end] == ["2024-07-01 17:00", "2024-07-02 17:00"]


def test_later_prices_never_change_earlier_results(make):
    full = [walk(500, 8, symbol="US500"), walk(500, 9, symbol="XAUUSD")]
    lim = Limits(max_open_risk_pct=1.5, daily_stop_pct=1)
    run = lambda x: make([(Turtle({}, "1d"), {"US500": x[0]}, 1.0), (Turtle({}, "1d"), {"XAUUSD": x[1]}, 1.0)], limits=lim).run()  # noqa: E731
    whole, half = run(full), run([b.slice(0, 350) for b in full])
    assert whole.equity["equity"][:349] == half.equity["equity"][:349] and len(half.trades) > 5


# ---------------------------------------------------------------- limits
def pair(make, limits, first=None, second=None, rows=None, **kw):
    a = Plan({1: first or buy(10)})
    b = Plan({2: second or buy(10, symbol="USTEC")})
    rows = rows or [FLAT] * 6
    symbol = b.orders[2].symbol
    return make([(a, {"US500": minutes(rows)}, 1.0), (b, {symbol: minutes(rows, symbol)}, 1.0)], limits=limits, **kw)


def test_open_risk_limit_cuts_then_refuses(make):
    # each trade risks 10 x 10 = 100, which is 1% of 10,000
    assert [t.lots for t in pair(make, Limits(max_open_risk_pct=2)).run().trades] == [10, 10]
    e = pair(make, Limits(max_open_risk_pct=1.6))
    assert [t.lots for t in e.run().trades] == [10, 6] and e.by_sleeve[1]["CUT_RISK"] == 1
    e = pair(make, Limits(max_open_risk_pct=1.4))  # 4 of 10 lots would fit, less than half
    assert [t.lots for t in e.run().trades] == [10] and e.by_sleeve[1]["REFUSED_RISK"] == 1


def test_a_stop_at_the_entry_frees_its_risk(make):
    class Free(Plan):
        def on_bar_close(self, ctx, symbol):
            if ctx.position(symbol):
                ctx.move_stop(symbol, 100.0, "breakeven")

    rows = [(100, 101, 100.5, 100.8)] * 6
    b = Plan({3: buy(10, symbol="USTEC")})
    e = make([(Free({1: buy(10)}), {"US500": minutes(rows)}, 1.0), (b, {"USTEC": minutes(rows, "USTEC")}, 1.0)], limits=Limits(max_open_risk_pct=1))
    assert [t.lots for t in e.run().trades] == [10, 10]


def test_a_trade_without_a_stop_is_not_counted_as_risk(make):
    falling = [FLAT, FLAT, (100, 100, 91, 91), (91, 92, 90.5, 91), (91, 92, 90.5, 91)]
    a, b = Plan({1: buy(10)}), Plan({3: buy(10, stop=None, symbol="USTEC")})  # the open trade fills the limit after the loss
    e = make([(a, {"US500": minutes(falling)}, 1.0), (b, {"USTEC": minutes(falling, "USTEC")}, 1.0)], limits=Limits(max_open_risk_pct=1))
    assert [t.lots for t in e.run().trades] == [10, 10]


def test_class_limit_only_counts_the_same_kind_of_market(make):
    lim = Limits(max_class_risk_pct=1)
    assert len(pair(make, lim).run().trades) == 1  # two stock indexes
    assert len(pair(make, lim, second=buy(10, symbol="XAUUSD")).run().trades) == 2


def test_trade_count_and_market_limits(make):
    e = pair(make, Limits(max_open_trades=1))
    assert len(e.run().trades) == 1 and e.by_sleeve[1]["REFUSED_TRADES"] == 1
    assert len(pair(make, Limits(max_per_market=1)).run().trades) == 2
    e = pair(make, Limits(max_per_market=1), second=buy(10))
    assert len(e.run().trades) == 1 and e.by_sleeve[1]["REFUSED_MARKET"] == 1


def test_an_order_is_judged_only_when_it_would_fill(make):
    far = EntryOrder("USTEC", 1, "stop", 10, level=150, stop_level=140, on_chart=True)
    e = pair(make, Limits(max_open_trades=1), second=far)
    e.run()
    assert not any(k.startswith("REFUSED") for k in e.by_sleeve[1])
    assert e.markets["1:USTEC"].state.orders  # still resting


def test_the_strategy_listed_first_gets_the_last_place(make):
    a, b = Plan({1: buy(10)}), Plan({1: buy(10, symbol="USTEC")})
    e = make([(a, {"US500": minutes([FLAT] * 3)}, 1.0), (b, {"USTEC": minutes([FLAT] * 3, "USTEC")}, 1.0)], limits=Limits(max_open_trades=1))
    assert [t.symbol for t in e.run().trades] == ["0:US500"]


def test_daily_stop_closes_everything_and_waits_for_the_next_day(make):
    # Tuesday: bought at 100, the bar closes at 97 (-300 = -3%). Wednesday starts at 18:00 New York.
    first = [FLAT, (100, 100, 97, 97), (96, 97, 95, 96), (96, 97, 95, 96)]
    idx = pd.DatetimeIndex([pd.Timestamp(f"2024-01-02 15:{m:02d}", tz="America/New_York") for m in range(4)]
                           + [pd.Timestamp(f"2024-01-02 18:{m:02d}", tz="America/New_York") for m in range(3)])
    frame = lambda rows: pd.DataFrame(rows + [(96, 97, 95, 96)] * 3, columns=["open", "high", "low", "close"], index=idx, dtype=float)  # noqa: E731
    a = Plan({1: buy(100, stop=50), 3: buy(1, stop=50), 5: buy(1, stop=50)})
    b = Plan({1: buy(1, stop=50, symbol="USTEC")})
    e = make([(a, {"US500": Bars.from_frame("US500", "1m", frame(first))}, 1.0),
              (b, {"USTEC": Bars.from_frame("USTEC", "1m", frame([FLAT] * 4))}, 1.0)], limits=Limits(daily_stop_pct=3))
    r = e.run()
    out = [(t.symbol, t.exit_reason, t.exit_price) for t in r.trades]
    assert out == [("0:US500", "daily_loss_stop", 96), ("1:USTEC", "daily_loss_stop", 100), ("0:US500", "end_of_test", 96)]
    assert r.stats["daily_stops"] == 1 and ("US500", "exit", "daily_loss_stop") in a.fills
    assert r.trades[2].entry_day == r.trades[0].entry_day + 1  # bar 3's order was refused, bar 5 is the next day


# ---------------------------------------------------------------- report
def test_weekly_returns_and_correlation_by_hand():
    monday = 19_723  # 2024-01-01
    days = [monday, monday + 4, monday + 7, monday + 11]
    w = weekly_returns(days, [[10, 100, 90, 50], [0, -50, -50, 60]], [1010, 1050, 1040, 1110], 1000)
    assert w == pytest.approx(np.array([[0.1, -0.05], [-50 / 1050, 110 / 1050]]))
    assert correlation(w) is None  # two weeks say nothing
    x = np.random.default_rng(1).normal(size=60)
    c = correlation(np.c_[x, -x, np.zeros(60)])
    assert c["matrix"][0][1] == pytest.approx(-1) and c["matrix"][0][2] is None and c["average"] == pytest.approx(-1)


def test_deepest_fall_names_who_caused_it():
    days = [19_723, 19_724, 19_725, 19_726]
    fall = deepest_fall(days, [1100, 900, 880, 1000], [[100, 20, 10, 50], [0, -120, -130, -50]], 1000)
    assert (fall["from"], fall["to"]) == ("2024-01-01", "2024-01-03")
    assert fall["pct"] == pytest.approx(20) and fall["by"] == [-90, -130] and fall["amount"] == -220
    assert deepest_fall(days[:1], [1100], [[100]], 1000) is None
    from_start = deepest_fall(days[:1], [900], [[-100]], 1000)
    assert from_start["by"] == [-100] and from_start["pct"] == pytest.approx(10)


def test_dates_must_be_shared_by_every_report():
    runs = [SimpleNamespace(start=pd.Timestamp(a).date(), end=pd.Timestamp(b).date()) for a, b in (("2020-01-01", "2024-01-01"), ("2022-01-01", "2026-01-01"))]
    cfg = lambda **kw: PortfolioConfig(sleeves=[{"run_id": "a", "share_pct": 50}], **kw)  # noqa: E731
    assert shared_dates(cfg(), runs) == (18_993, 19_723)
    with pytest.raises(ValueError, match="only share 2022-01-01 to 2024-01-01"):
        shared_dates(cfg(start="2021-01-01"), runs)
    with pytest.raises(ValidationError, match="added once"):
        PortfolioConfig(sleeves=[{"run_id": "a", "share_pct": 50}] * 2)
