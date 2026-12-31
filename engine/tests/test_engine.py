"""Hand-calculated fills and accounting, and the no-look-ahead check."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from backtester.bars import Bars, Days, iso_to_day, wilder_atr
from backtester.engine import Engine, Instrument, trade_rows
from backtester.fills import EntryOrder, State, replay_bar
from backtester.strategies.base import Strategy
from backtester.strategies.turtle import Turtle


def daily(rows, symbol="X", start="2024-01-01", freq="B"):
    idx = pd.date_range(start, periods=len(rows), freq=freq, tz="UTC")
    return Bars.from_frame(symbol, "1d", pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx, dtype=float))


def walk(n, seed, freq="B", start="2020-01-01", symbol="X", drift=0.0006):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(drift, 0.012, n)))
    open_ = np.r_[100, close[:-1]] * np.exp(rng.normal(0, 0.002, n))
    high = np.maximum(open_, close) * np.exp(np.abs(rng.normal(0, 0.005, n)))
    low = np.minimum(open_, close) * np.exp(-np.abs(rng.normal(0, 0.005, n)))
    idx = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    return Bars.from_frame(symbol, "1d", pd.DataFrame({"open": open_, "high": high, "low": low, "close": close}, index=idx))


class Once(Strategy):
    """Places one order on a chosen day."""

    params, timeframes, default_timeframe = (), ("1d",), "1d"

    def __init__(self, order, on, close_on=None):
        super().__init__()
        self.order, self.on, self.close_on = order, on, close_on

    def on_day(self, ctx, symbol, day):
        n = ctx.completed_days(symbol)
        if n == self.on:
            ctx.enter(self.order)
        if n == self.close_on:
            ctx.close(symbol, "timed")


def run(strategy, bars, inst=None, capital=10_000, **kw):
    inst = inst or Instrument("X", contract_size=1, min_lot=0.01, lot_step=0.01, leverage=1000)
    return Engine(strategy, {"X": bars}, {"X": inst}, capital=capital, start_day=int(bars.day[0]),
                  end_day=int(bars.day[-1]), **kw).run()


# ---------------------------------------------------------------- single-bar fills
def test_buy_stop_fills_at_level_plus_spread_and_slippage():
    s = State(None, [EntryOrder("X", 1, "stop", 1, level=105, stop_distance=10, on_chart=True)])
    s, note = replay_bar(s, 100, 110, 99, 108, 0, spread=0.5, slip=0.2)
    assert note is None
    assert s.fills[0].price == pytest.approx(105.7)
    assert s.position.stop == pytest.approx(95.7)


def test_gap_through_the_level_fills_at_the_open():
    s = State(None, [EntryOrder("X", 1, "stop", 1, level=105, on_chart=True)])
    s, _ = replay_bar(s, 107, 110, 106, 108, 0, spread=0, slip=0)
    assert (s.fills[0].price, s.fills[0].gap) == (107, True)


def test_broker_buy_stop_triggers_on_the_ask():
    s = State(None, [EntryOrder("X", 1, "stop", 1, level=105)])
    s, _ = replay_bar(s, 100, 104.6, 99, 104, 0, spread=0.5, slip=0)
    assert s.fills[0].price == pytest.approx(105)


def test_short_stop_and_target_use_the_ask():
    s = State(None, [EntryOrder("X", -1, "stop", 1, level=95, stop_level=100, target_level=90)])
    s, _ = replay_bar(s, 97, 97.5, 94, 94.5, 0, spread=0.5, slip=0)
    assert s.fills[0].price == 95
    kept, _ = replay_bar(s.copy(), 94, 95, 90.3, 91, 0, spread=0.5, slip=0)  # bid 90.3 is ask 90.8, target not reached
    assert kept.position is not None
    hit, _ = replay_bar(s.copy(), 94, 95, 89.4, 91, 0, spread=0.5, slip=0)
    assert (hit.fills[-1].tag, hit.fills[-1].price) == ("target", 90)
    stopped, _ = replay_bar(s.copy(), 98, 99.6, 97, 98, 0, spread=0.5, slip=0)
    assert stopped.fills[-1].price == pytest.approx(100)


def test_ambiguous_bar_uses_the_worse_case_then_finer_bars():
    def fresh():
        s = State(None, [EntryOrder("X", 1, "market", 1, stop_level=95, target_level=105)])
        s, _ = replay_bar(s, 100, 101, 99, 100, 0, spread=0, slip=0)
        s.fills = []
        return s

    worst, note = replay_bar(fresh(), 100, 106, 94, 100, 1, spread=0, slip=0)
    assert worst.fills[0].tag == "stop" and worst.fills[0].ambiguous and note["settled_by"] == "worse case"
    fine = lambda: [(100, 106, 100, 105.5, 1), (105.5, 105.5, 94, 100, 2)]  # noqa: E731
    best, note = replay_bar(fresh(), 100, 106, 94, 100, 1, spread=0, slip=0, detail=fine)
    assert best.fills[0].tag == "target" and note["settled_by"] == "finer bars"


# ---------------------------------------------------------------- account
def test_round_trip_costs_by_hand():
    bars = daily([(100, 101, 99, 100)] * 3 + [(110, 111, 109, 110)] * 3)
    inst = Instrument("X", contract_size=10, spread=0.4, slippage=0.1, commission_per_lot_side=3, swap_long_pct=-3.65,
                      leverage=100)
    # enters day 1 (Tuesday) open 100, closes day 4 (Friday) open 110, two lots
    r = run(Once(EntryOrder("X", 1, "market", 2, stop_level=50), 1, close_on=4), bars, inst)
    t = r.trades[0]
    assert (t.entry_price, t.exit_price) == (pytest.approx(100.5), pytest.approx(109.9))
    assert t.commission == 12
    assert t.spread_cost == pytest.approx(0.4 * 20)
    assert t.slippage_cost == pytest.approx(0.2 * 20)
    # three nights at the prior close (100, 100, 110) x 20 units x 3.65% / 365
    assert t.swap == pytest.approx(-(100 + 100 + 110) * 20 * 0.0001)
    assert t.gross == pytest.approx((110 - 100) * 20)
    assert t.net == pytest.approx(200 - 12 - 8 - 4 - 0.62)
    assert r.stats["final_equity"] == pytest.approx(10_000 + t.net)


def test_weekend_charges_three_nights():
    bars = daily([(100, 101, 99, 100)] * 7)  # Mon 1 Jan 2024
    inst = Instrument("X", swap_long_pct=-36.5, leverage=100)
    r = run(Once(EntryOrder("X", 1, "market", 1), 4, close_on=5), bars, inst)  # Friday open to Monday open
    assert r.trades[0].swap == pytest.approx(-100 * 0.001 * 3)


def test_margin_limit_rejects_the_order():
    bars = daily([(100, 101, 99, 100)] * 4)
    r = run(Once(EntryOrder("X", 1, "market", 3000), 1), bars, Instrument("X", leverage=20))
    assert not r.trades and r.stats["margin_rejections"] == 1


def test_every_market_can_trade_on_the_first_bar():
    class Buy(Once):
        def on_day(self, ctx, symbol, day):
            if ctx.completed_days(symbol) == 0:
                ctx.enter(EntryOrder(symbol, 1, "market", 1))

    bars = {s: daily([(100, 101, 99, 100)] * 4, s) for s in ("A", "B", "C")}
    r = Engine(Buy(None, None), bars, {s: Instrument(s, leverage=20) for s in bars}, capital=10_000,
               start_day=int(bars["A"].day[0]), end_day=int(bars["A"].day[-1])).run()
    assert [t.symbol for t in r.trades] == ["A", "B", "C"] and "margin_rejections" not in r.stats


# ---------------------------------------------------------------- Turtle
def turtle_bars():
    rows = [(100, 102, 98, 100)] * 110  # true range 4 every day, so ATR is 4
    rows += [(101, 106, 100, 105)]  # breaks the 20-day high of 102
    rows += [(105 + 3 * i, 109 + 3 * i, 104 + 3 * i, 108 + 3 * i) for i in range(12)]
    rows += [(138, 139, 100, 101)]
    return daily(rows)


def test_turtle_entry_size_and_trailing_exit_by_hand():
    bars = turtle_bars()
    r = run(Turtle(), bars)
    t = r.trades[0]
    assert t.entry_price == pytest.approx(102.01)  # one tick above the 20-day high
    assert t.stop == pytest.approx(98)  # the 10-day low is closer than 102.01 - 2 x 4 = 94.01
    assert t.lots == pytest.approx(25)  # 2% of 10,000 = 200, over a 2 ATR stop of 8
    # the ten days before the last bar have a lowest low of 104 + 3 x 2 = 110
    assert (t.exit_price, t.exit_reason) == (110, "trailing_stop")
    assert t.net == pytest.approx(7.99 * 25)


def test_wilder_atr_by_hand():
    h, low, c = np.array([10.0, 12, 11, 15]), np.array([8.0, 9, 10, 12]), np.array([9.0, 11, 10, 14])
    # true ranges 2, 3, 1, 5
    assert wilder_atr(h, low, c, 2).tolist()[1:] == pytest.approx([2.5, 1.75, 3.375])


def test_too_small_account_records_missed_breakouts():
    r = run(Turtle(), turtle_bars(), Instrument("X", contract_size=1000, min_lot=0.1, lot_step=0.1, leverage=1000))
    assert not r.trades and r.stats["TOO_SMALL"] > 0


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_no_look_ahead(seed):
    """Cutting off or altering the future must not change anything that happened before the cut."""
    bars = walk(700, seed)
    full = run(Turtle(), bars)
    assert len(full.trades) > 5
    cut = 450
    day = int(bars.day[cut])
    altered = bars.slice(0, len(bars))
    for name in ("open", "high", "low", "close"):
        a = getattr(bars, name).copy()
        a[cut:] *= 0.5
        setattr(altered, name, a)
    for other in (run(Turtle(), bars.slice(0, cut)), run(Turtle(), altered)):
        a = [x for x in trade_rows(full.trades) if x["exit_day"] < day]
        b = [x for x in trade_rows(other.trades) if x["exit_day"] < day and x["exit_reason"] != "end_of_test"]
        a = [x for x in a if x["exit_day"] < day - 1]
        b = [x for x in b if x["exit_day"] < day - 1]
        assert a and [{k: v for k, v in x.items() if k != "r"} for x in a] == [{k: v for k, v in x.items() if k != "r"} for x in b]


def test_equity_reconciles_with_trades():
    bars = walk(900, 7)
    inst = Instrument("X", spread=0.05, slippage=0.02, commission_per_lot_side=1, swap_long_pct=-6, leverage=100)
    r = run(Turtle(), bars, inst)
    assert r.stats["final_equity"] == pytest.approx(10_000 + sum(t.net for t in r.trades))
    assert all(low <= eq + 1e-9 for low, eq in zip(r.equity["low"], r.equity["equity"], strict=True))
    for t in r.trades:
        assert t.net == pytest.approx(t.gross - t.spread_cost - t.slippage_cost - t.commission + t.swap)


# ---------------------------------------------------------------- day-trading version
def hourly(days, price, start="2024-01-01", short=()):
    """24-hour bars, 18:00 to 17:00 New York like futures; `price(k)` is the flat price on trading day k.
    Days in `short` stop trading at 13:00."""
    rows, idx = [], []
    for k in range(days):
        d = pd.Timestamp(start) + pd.tseries.offsets.BDay(k)
        first = d - pd.Timedelta(hours=6)
        for h in range(19 if k in short else 23):
            idx.append(first + pd.Timedelta(hours=h))
            p = price(k, h)
            rows.append((p, p + 1, p - 1, p))
    return Bars.from_frame("X", "1h", pd.DataFrame(rows, columns=["open", "high", "low", "close"], dtype=float,
                                                  index=pd.DatetimeIndex(idx).tz_localize("America/New_York")))


def test_trading_day_starts_at_1700_new_york():
    b = hourly(3, lambda k, h: 100)
    assert len(Days.from_bars(b).day) == 3
    assert b.day[0] == iso_to_day("2024-01-01") and b.minute[0] == 18 * 60


def test_day_trading_closes_reopens_and_pays_no_swap():
    b = hourly(125, lambda k, h: 100 if k < 110 else 110 + (k - 110))
    inst = Instrument("X", spread=0.2, swap_long_pct=-10, leverage=1000)
    r = run(Turtle({"mode": "day_trading"}, "1h"), b, inst)
    t = r.trades[0]
    assert len(r.trades) == 1 and t.swap == 0
    mine = [x for x in r.legs if x["trade_id"] == t.id]
    ny = lambda x: pd.Timestamp(x["ts"], tz="UTC").tz_convert("America/New_York").strftime("%H:%M")  # noqa: E731
    assert {ny(x) for x in mine if x["reason"] == "daily_close"} == {"16:00"}
    assert {ny(x) for x in mine if x["reason"] == "reopen"} == {"18:00"}
    assert t.spread_cost == pytest.approx(0.2 * t.lots * t.legs)


def test_day_trading_is_flat_before_an_early_close():
    b = hourly(125, lambda k, h: 100 if k < 110 else 110 + (k - 110), short=(110, 115))  # 110 is the entry day
    r = run(Turtle({"mode": "day_trading"}, "1h"), b, Instrument("X", swap_long_pct=-10, leverage=1000))
    t = r.trades[0]
    ny = lambda x: pd.Timestamp(x["ts"], tz="UTC").tz_convert("America/New_York").strftime("%H:%M")  # noqa: E731
    closes = [ny(x) for x in r.legs if x["reason"] == "daily_close"]
    assert len(r.trades) == 1 and t.swap == 0
    assert closes.count("13:00") == 2 and set(closes) == {"13:00", "16:00"}
    assert r.stats["final_equity"] == pytest.approx(10_000 + t.net)


def test_day_trading_needs_intraday_bars():
    with pytest.raises(ValueError, match="intraday"):
        Turtle({"mode": "day_trading"}, "1d")
