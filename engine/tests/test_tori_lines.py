"""Tori's trend lines: the connected lines by hand, one trade by hand, each rule, and no look-ahead."""

from __future__ import annotations

from itertools import pairwise

import numpy as np
import pandas as pd
import pytest

from backtester.bars import Bars
from backtester.engine import Instrument, trade_rows
from backtester.strategies.tori_lines import Hull, ToriLines

from .test_engine import run
from .test_percoco_scalp import noisy

INST = Instrument("X", contract_size=1, min_lot=0.001, lot_step=0.001, tick_size=0.01, leverage=1000)
WARM = 20 * 96  # twenty days of 15-minute bars, each moving 10 points, so a day's range is 10
SMALL = {"sides": "long", "history": 20, "shortest": 5, "swing": 2, "buffer": 2, "near": 10, "away": 40}


def chart(path, start="2026-03-02 22:00"):
    """Twenty quiet days between 110 and 120, then the given closes. Each bar opens at the last close, with no extra wick."""
    quiet = 115 + 5 * np.sin(np.arange(WARM) * 2 * np.pi / 96)
    path = np.r_[quiet, np.asarray(path, dtype=float)]
    o = np.r_[path[0], path[:-1]]
    idx = pd.date_range(start, periods=len(path), freq="15min", tz="UTC")
    return Bars.from_frame("X", "15m", pd.DataFrame({"open": o, "high": np.maximum(o, path), "low": np.minimum(o, path), "close": path}, index=idx))


def leg(a, b, n):
    return np.linspace(a, b, n + 1)[1:]


# Each bar opens at the last close, so a low shows on two bars and the later one counts: 100 on bar 21 and 104 on bar 41.
# That line rises 0.2 a bar and stands at 108 on bar 61.
STORY = np.concatenate([leg(115, 100, 21), leg(100, 112, 10), leg(112, 104, 10), leg(104, 118, 10), leg(118, 108.5, 9), [108.3, 109.3]])


def play(after, params=None, flip=False, story=STORY):
    b = chart(np.r_[story, after])
    if flip:
        b.open, b.close, b.high, b.low = 300 - b.open, 300 - b.close, 300 - b.low, 300 - b.high
    return run(ToriLines({**SMALL, **(params or {})}), b, INST, capital=100_000), b


def test_hull_is_her_chain_of_lines():
    low = np.array([9, 5, 1, 6, 3, 7, 8, 7, 12, 14, 13, 20], dtype=float)
    h = Hull(low)
    h.rebuild(0, 11)
    assert [p[0] for p in h.points] == [2, 4, 7, 10, 11]  # starts at the lowest low; each corner is a higher low
    lines = list(h.lines(1))[::-1]
    assert all(a.b == b.a and a.slope < b.slope for a, b in pairwise(lines))  # connected, and steeper each time
    for line in lines:
        x = np.arange(line.a, 12)
        assert (low[x] >= line.at(x) - 1e-9).all()  # price never crosses a line
    step = Hull(low)
    for i in range(len(low)):
        step.add(i)
    assert step.points == h.points
    assert [(x.a, x.b) for x in h.lines(3)] == [(7, 10), (4, 7)]


def test_one_long_by_hand():
    r, b = play(np.r_[leg(109.3, 130, 20), leg(130, 100, 20)])
    t = r.trades[0]
    i = WARM + 62  # the candle from 108.3 to 109.3 is bar 61
    assert t.entry_ts == b.ts[i] and t.entry_price == pytest.approx(109.3) and t.side == 1 and t.setup == "Up_line"
    assert 108 - t.stop == pytest.approx(0.2, abs=0.02)  # 2% of a day's range of about 10
    assert t.lots == pytest.approx(400 / (109.3 - t.stop), abs=0.001)
    line = 108 + 0.2 * np.arange(len(b) - i + 1)
    out = int(np.flatnonzero(b.close[i - 1:] < line)[0]) + i  # first close through the line, then the next open
    assert t.exit_reason == "line_break" and t.exit_ts == b.ts[out] and t.exit_price == pytest.approx(b.open[out])


def test_shorts_mirror_longs():
    after = np.r_[leg(109.3, 130, 20), leg(130, 100, 20)]
    long, short = play(after)[0].trades[0], play(after, {"sides": "short"}, flip=True)[0].trades[0]
    assert short.side == -1 and short.setup == "Down_line" and short.entry_ts == long.entry_ts and short.exit_ts == long.exit_ts
    assert short.stop == pytest.approx(300 - long.stop) and short.net == pytest.approx(long.net)


@pytest.mark.parametrize(("params", "story"), [
    ({"near": 0}, STORY),  # the low at 108.3 is above the line
    ({"away": 200}, STORY),  # price never moved that far from the line
    ({"shortest": 25}, STORY),  # the line is 20 bars long
    ({"sides": "short"}, STORY),
    ({}, np.r_[STORY[:-2], 107.0, 109.3]),  # a close at 107 finished the line
])
def test_no_trade_when_a_rule_fails(params, story):
    first = WARM + 62
    r, b = play(leg(109.3, 112, 5), params, story=story)
    assert not [t for t in r.trades if t.entry_ts == b.ts[first]]
    assert [t for t in play(leg(109.3, 112, 5))[0].trades if t.entry_ts == b.ts[first]]


def test_touch_enters_on_any_candle_that_holds():
    falling = np.r_[STORY[:-1], 108.25]  # a falling candle that closes above the line at 108
    first = WARM + 62
    assert not [t for t in play([110, 112], story=falling)[0].trades if t.entry_ts == play([110, 112], story=falling)[1].ts[first]]
    r, b = play([110, 112], {"signal": "touch"}, story=falling)
    assert r.trades[0].entry_ts <= b.ts[first]


def test_stop_moves_under_a_swing_low_near_the_line():
    # up to 120, back to 113.2 on bar 85 where the line is at 112.8, up again, then a fall through everything
    after = np.r_[leg(109.3, 120, 12), leg(120, 113.2, 12), leg(113.2, 120, 6), [90]]
    moved, still = play(after)[0].trades[0], play(after, {"trail": "off"})[0].trades[0]
    assert moved.exit_reason == "trail" and still.exit_reason == "stop"
    low, line = 113.2, 104 + 0.2 * (85 - 41)
    assert moved.exit_price == pytest.approx(min(low, line + 0.4) - 0.2, abs=0.05)  # two bars later the swing is known
    far = np.r_[leg(109.3, 130, 12), leg(130, 120, 12), leg(120, 126, 6), [90]]
    assert play(far)[0].trades[0].exit_reason == "stop"  # that swing low is far from the line
    assert play(far, {"trail": "any"})[0].trades[0].exit_reason == "trail"


def test_chart_line_is_the_traded_line():
    r, b = play(np.r_[leg(109.3, 130, 20), leg(130, 100, 20)])
    v = ToriLines(SMALL).trade_lines(b, trade_rows(r.trades)[0])[0]["values"]
    assert np.isnan(v[:WARM + 21]).all() and v[WARM + 21] == pytest.approx(100) and v[WARM + 41] == pytest.approx(104)
    assert v[WARM + 61] == pytest.approx(108)


@pytest.mark.parametrize("extra", [{}, {"signal": "touch", "trail": "any", "history": 20}])
def test_no_look_ahead_and_sane_trades(extra):
    m = noisy(120_000)
    at = np.arange(0, len(m), 15)
    b = Bars.from_frame("X", "15m", pd.DataFrame(
        {"open": m.open[at], "high": np.maximum.reduceat(m.high, at), "low": np.minimum.reduceat(m.low, at), "close": m.close[np.r_[at[1:], len(m)] - 1]},
        index=pd.to_datetime(m.ts[at], utc=True)))
    extra = {"history": 30, **extra}
    full = run(ToriLines(extra), b, INST, capital=100_000)
    cut = len(b) * 3 // 4 + 7
    altered = b.slice(0, len(b))
    for name in ("open", "high", "low", "close"):
        a = getattr(b, name).copy()
        a[cut:] *= 0.7
        setattr(altered, name, a)
    before = lambda r: [x for x in trade_rows(r.trades) if x["exit_ts"] < b.ts[cut]]  # noqa: E731
    assert len(before(full)) > 5
    assert before(full) == before(run(ToriLines(extra), altered, INST, capital=100_000))
    assert all((t.entry_price - t.stop) * t.side > 0 for t in full.trades)
    assert {t.exit_reason for t in full.trades} <= {"stop", "trail", "line_break", "end_of_test"}
