"""Linda Raschke's breakout: one trade of each exit by hand, the filters, the quarterly unit, and no look-ahead."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from backtester.bars import Bars
from backtester.engine import Instrument, trade_rows
from backtester.strategies.raschke_breakout import RaschkeBreakout, day_types

from .test_engine import run
from .test_percoco_scalp import noisy

INST = Instrument("X", contract_size=1, min_lot=0.001, lot_step=0.001, tick_size=0.01, leverage=1000)
QUIET = [100, 105, 95, 100]  # a day's range of 10, so 40% is 4 points
WARM = 14


def chart(*days, start="2026-10-05", close="16:30", warm=WARM):
    """Each day runs from 9:30 to `close` New York through the given prices, evenly spaced; the last one is held for the final hour."""
    frames = []
    days = [QUIET] * warm + list(days)
    for date, prices in zip(pd.bdate_range(start, periods=len(days)), days, strict=True):
        idx = pd.date_range(f"{date.date()} 09:30", f"{date.date()} {close}", freq="15min", tz="America/New_York")
        n = len(idx)
        path = np.r_[np.interp(np.linspace(0, len(prices) - 1, n - 4), np.arange(len(prices)), prices), [prices[-1]] * 4]
        o = np.r_[prices[0], path[:-1]]
        frames.append(pd.DataFrame({"open": o, "high": np.maximum(o, path), "low": np.minimum(o, path), "close": path}, index=idx))
    return Bars.from_frame("X", "15m", pd.concat(frames))


def play(*days, bars=None, **params):
    b = bars or chart(*days)
    r = run(RaschkeBreakout({"distance": 40, **params}), b, INST, capital=100_000)
    first = np.unique(b.day)[WARM]
    return [t for t in r.trades if t.entry_day >= first], b, r


def test_a_winner_is_kept_into_the_next_day():
    t = play([100, 108, 110], [110, 111, 112])[0][0]
    assert t.setup == "Breakout_up" and t.entry_price == pytest.approx(104, abs=0.1) and t.stop == pytest.approx(100, abs=0.1)
    assert t.exit_reason == "time_exit" and np.busday_count(np.datetime64(t.entry_day, 'D'), np.datetime64(t.exit_day, 'D')) == 1 and t.exit_price == pytest.approx(112)
    assert pd.Timestamp(t.exit_ts, tz="UTC").tz_convert("America/New_York").strftime("%H:%M") == "16:00"
    assert t.lots == pytest.approx(500 / 4, rel=0.05)


def test_a_loser_ends_with_the_session():
    t = play([100, 105, 103, 103], [103, 110])[0][0]
    assert t.exit_reason == "session_end" and t.exit_day == t.entry_day and t.exit_price == pytest.approx(103)


def test_shorts_mirror_longs():
    t = play([100, 92, 90], [90, 89, 88])[0][0]
    assert t.setup == "Breakout_down" and t.side == -1 and t.entry_price == pytest.approx(96, abs=0.1)
    assert t.exit_reason == "time_exit" and t.exit_price == pytest.approx(88) and t.r == pytest.approx(2, abs=0.1)


def test_the_stop_and_one_trade_a_day():
    trades = play([100, 105, 99, 90, 85])[0]
    assert len(trades) == 1 and trades[0].exit_reason == "stop" and trades[0].r == pytest.approx(-1)


def test_every_exit():
    day = [100, 106, 108, 108]
    assert play(day, [108, 120], exit="day")[0][0].exit_price == pytest.approx(108)
    small = play([100, 106, 110, 108], exit="small")[0][0]
    assert small.exit_reason == "target" and small.exit_price == pytest.approx(109, abs=0.15)  # half a day's range above the entry
    large = play(day, [108, 120], [120, 140], exit="large", hold=5)[0][0]
    assert large.exit_reason == "target" and large.exit_price == pytest.approx(134, abs=0.3)
    timed = play(day, [108, 109], [109, 110], [110, 111], exit="large", hold=2)[0][0]
    assert timed.exit_reason == "time_exit" and timed.exit_price == pytest.approx(110)
    trail = play(day, [108, 120], [120, 110], exit="trail", trail=50, hold=5)[0][0]
    assert trail.exit_reason == "trail" and trail.exit_price == pytest.approx(115, abs=0.2)  # five points under the high of 120


def test_orders_end_with_their_window():
    late = [100, 102, 102, 102, 102, 110]  # reaches 104 only in the afternoon
    assert not play(late)[0]
    assert len(play(late, window=390)[0]) == 1


def test_first_hour_breakout():
    b = chart([100, 102, 99, 101, 108, 108])
    t = play(bars=b, entry="hour", window=300)[0][0]
    day = np.flatnonzero(b.day == t.entry_day)[:4]
    assert t.side == 1 and t.entry_price == pytest.approx(b.high[day].max()) and t.entry_ts >= b.ts[day[-1]] + b.tf_ns


def test_two_day_rhythm():
    down, up = [100, 103, 92, 93], [93, 90, 103, 103]
    assert [t.side for t in play(down, down, [93, 100, 101], rhythm="on")[0]][-1:] == [1]
    first = np.unique(chart(down, down, [93, 80, 80]).day)[-1]
    assert not [t for t in play(down, down, [93, 80, 80], rhythm="on")[0] if t.entry_day == first]  # only the long is allowed
    b = chart(down, up)
    kinds = day_types(b, b.minute, 570, 960)
    assert [kinds[int(d)] for d in np.unique(b.day)[-2:]] == [-1, 1]


def test_the_unit_changes_only_with_the_quarter():
    wild = [100, 112, 88, 100]
    b = chart(*([wild] * 75), warm=0)
    fixed = run(RaschkeBreakout({}), b, INST, capital=100_000).trades
    quarter = lambda t: pd.Timestamp(t.entry_ts).quarter  # noqa: E731
    lots = {q: {t.lots for t in fixed if quarter(t) == q} for q in {quarter(t) for t in fixed}}
    assert len(lots) == 2 and all(len(v) == 1 for v in lots.values())
    assert len({t.lots for t in run(RaschkeBreakout({"sizing": "trade"}), b, INST, capital=100_000).trades}) > 10


def test_a_short_day_closes_at_its_last_bar():
    b = chart([100, 105, 103, 103], [103, 103])
    last = np.unique(b.day)[WARM]
    keep = np.flatnonzero((b.day != last) | (b.minute < 13 * 60))
    f = pd.DataFrame({k: getattr(b, k)[keep] for k in ("open", "high", "low", "close")}, index=pd.to_datetime(b.ts[keep], utc=True))
    t = play(bars=Bars.from_frame("X", "15m", f), exit="day")[0][0]
    assert t.exit_reason == "session_end" and pd.Timestamp(t.exit_ts, tz="UTC").tz_convert("America/New_York").strftime("%H:%M") == "13:00"


def test_the_dax_session_follows_frankfurt_time():
    idx = pd.date_range("2026-03-10 07:00", "2026-04-02 21:00", freq="15min", tz="UTC")  # US clocks change first, European ones on 29 March
    o = np.full(len(idx), 100.0)
    b = Bars.from_frame("GER40", "15m", pd.DataFrame({"open": o, "high": o, "low": o, "close": o}, index=idx))
    s = RaschkeBreakout({})
    s.start(type("C", (), {"bars": lambda self, x: (b, 0)})(), ["GER40"])
    at = pd.DatetimeIndex(b.ts[s.m["GER40"].minute == 540], tz="UTC")
    assert {t.hour for t in at if t < pd.Timestamp("2026-03-29", tz="UTC")} == {8} and {t.hour for t in at if t > pd.Timestamp("2026-03-29", tz="UTC")} == {7}


@pytest.mark.parametrize("extra", [{}, {"entry": "hour", "exit": "trail", "hold": 5, "trail": 60}, {"rhythm": "on", "exit": "large", "large": 80, "hold": 3}, {"exit": "small"}])
def test_no_look_ahead_and_sane_trades(extra):
    m = noisy(260_000)
    at = np.arange(0, len(m), 15)
    b = Bars.from_frame("X", "15m", pd.DataFrame(
        {"open": m.open[at], "high": np.maximum.reduceat(m.high, at), "low": np.minimum.reduceat(m.low, at), "close": m.close[np.r_[at[1:], len(m)] - 1]},
        index=pd.to_datetime(m.ts[at], utc=True)))
    full = run(RaschkeBreakout(extra), b, INST, capital=100_000)
    cut = len(b) * 3 // 4 + 7
    altered = b.slice(0, len(b))
    for name in ("open", "high", "low", "close"):
        a = getattr(b, name).copy()
        a[cut:] *= 0.7
        setattr(altered, name, a)
    before = lambda r: [x for x in trade_rows(r.trades) if x["exit_ts"] < b.ts[cut]]  # noqa: E731
    assert len(before(full)) > 2
    assert before(full) == before(run(RaschkeBreakout(extra), altered, INST, capital=100_000))
    assert all((t.entry_price - t.stop) * t.side > 0 for t in full.trades)
    assert {t.exit_reason for t in full.trades} <= {"stop", "trail", "target", "session_end", "time_exit", "end_of_test"}
