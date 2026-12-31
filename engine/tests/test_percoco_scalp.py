"""Percoco's scalp: structure and gaps by hand, one full trade by hand, and no look-ahead."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from backtester.bars import Bars
from backtester.engine import Instrument, trade_rows
from backtester.strategies.percoco_scalp import PercocoScalp
from backtester.strategies.structure import Structure, gap, retraced

from .test_engine import run

INST = Instrument("X", contract_size=1, min_lot=0.001, lot_step=0.001, tick_size=0.01, leverage=1000)


def minute_bars(path, start="2026-10-05 00:00"):
    """1-minute bars that join the given closes: each opens at the previous close, with no extra wick."""
    path = np.asarray(path, dtype=float)
    o = np.r_[path[0], path[:-1]]
    idx = pd.date_range(start, periods=len(path), freq="min", tz="UTC")
    return Bars.from_frame("X", "1m", pd.DataFrame({"open": o, "high": np.maximum(o, path), "low": np.minimum(o, path), "close": path}, index=idx))


def test_structure_needs_a_confirmed_swing_and_a_close():
    s = Structure(1)
    bar = lambda h, low, c: (c, h, low, c)  # noqa: E731
    assert s.add(bar(10, 8, 9)) is None and s.add(bar(12, 9, 11)) is None and s.swing_high is None
    assert s.add(bar(11, 7, 8)) is None and s.swing_high == 12  # known only after the next bar closed
    assert s.add(bar(12.5, 7.5, 11.9)) is None and s.swing_low == 7  # a wick through 12 is not a break
    assert s.add(bar(13, 11, 12.6)) == (1, False)  # the first break sets the trend
    assert s.add(bar(12.6, 6, 6.5)) == (-1, True) and s.trend == -1


def test_gap_and_retracement():
    assert gap((0, 10, 8, 9), (0, 14, 12, 13), 1) == (10, 12) and gap((0, 10, 8, 9), (0, 14, 9.9, 13), 1) is None
    assert gap((0, 14, 12, 13), (0, 10, 8, 9), -1) == (10, 12)
    assert retraced(38.2, 0, 100) == pytest.approx(0.618) and retraced(61.8, 100, 0) == pytest.approx(0.618)


def leg(a, b, n):
    return np.linspace(a, b, n + 1)[1:]


def story(end):
    """A fall, a 15-minute turn up through the last swing high, a return into the lower gap, and a 1-minute turn."""
    return np.concatenate([
        [1000.0], leg(1000, 900, 59),  # down
        leg(900, 930, 45), leg(930, 800, 60),  # swing high at 930, then the low of the move at 800
        leg(800, 1000, 75),  # up through 930: change of character, leaving gaps
        leg(1000, 868, 60),  # back into the cheaper half
        [871, 866, 861, 858, 862, 867, 866, 862, 857, 854, 856, 862, 869, 876],  # swing high at 867, low 854, turn at 869
        end])


def play(path, params=None, inst=INST):
    s = PercocoScalp({"swing_slow": 1, "swing_fast": 1, **(params or {})})
    return run(s, minute_bars(path), inst, capital=100_000)


def test_one_long_by_hand():
    # turn: 854, 856, 862, 869. Gap between the first bar's high (857) and the third bar's low (856)? None there;
    # the bar to 869 opens at 862, so candles 856 and 869 leave 856 to 862, middle 859
    r = play(story([872, 866, 858, 864, 872, 880, 890, 900]))
    t = r.trades[0]
    assert t.side == 1 and t.setup == "gap_entry"
    assert t.stop == pytest.approx(853.99)  # one tick beyond the low at 854
    risk = t.entry_price - t.stop
    assert t.exit_reason == "target" and t.exit_price == pytest.approx(t.entry_price + 4 * risk)
    assert t.lots == pytest.approx(1000 / risk, abs=0.001) and t.r == pytest.approx(4, abs=0.01)
    assert t.entry_price == pytest.approx(859)


def test_breakeven_after_a_new_high_and_the_plain_stop():
    be = play(story([872, 866, 858, 864, 872, 878, 870, 850])).trades[0]
    assert be.exit_reason == "breakeven" and be.net == pytest.approx(0, abs=1e-6)
    off = play(story([872, 866, 858, 864, 872, 878, 870, 850]), {"breakeven": False}).trades[0]
    assert off.exit_reason == "stop" and off.r == pytest.approx(-1)
    assert not play(story([872, 880, 890, 900, 910])).trades  # price never came back to the gap


def test_size_is_cut_to_the_margin():
    r = play(story([872, 866, 858, 864, 872, 880, 890, 900]), inst=Instrument("X", min_lot=0.001, lot_step=0.001, tick_size=0.01, leverage=1))
    t = r.trades[0]
    assert t.lots == pytest.approx(95_000 / 859, abs=0.001) and r.stats["SIZE_CUT"] == 1 and "margin_rejections" not in r.stats


def test_shorts_mirror_longs():
    path = story([872, 866, 858, 864, 872, 880, 890, 900])
    long, short = play(path).trades[0], play(2000 - path).trades[0]
    assert short.side == -1 and short.entry_price == pytest.approx(2000 - long.entry_price)
    assert short.stop == pytest.approx(2000 - long.stop) and short.net == pytest.approx(long.net)


def noisy(n=90_000, seed=8):
    rng = np.random.default_rng(seed)
    close = 50_000 * np.exp(np.cumsum(rng.normal(0, 0.0005, n)))
    o = np.r_[50_000, close[:-1]]
    h, low = np.maximum(o, close) * (1 + rng.exponential(1e-4, n)), np.minimum(o, close) * (1 - rng.exponential(1e-4, n))
    idx = pd.date_range("2026-03-02", periods=n, freq="min", tz="UTC")
    return Bars.from_frame("X", "1m", pd.DataFrame({"open": o, "high": h, "low": low, "close": close}, index=idx))


@pytest.mark.parametrize("extra", [{}, {"stop_at": "block", "swing_slow": 3, "swing_fast": 3}])
def test_no_look_ahead_and_sane_trades(extra):
    b = noisy()
    full = run(PercocoScalp(extra), b, INST, capital=100_000)
    cut = len(b) // 2 + 7
    altered = b.slice(0, len(b))
    for name in ("open", "high", "low", "close"):
        a = getattr(b, name).copy()
        a[cut:] *= 0.7
        setattr(altered, name, a)
    before = lambda r: [x for x in trade_rows(r.trades) if x["exit_ts"] < b.ts[cut]]  # noqa: E731
    assert len(before(full)) > 5
    assert before(full) == before(run(PercocoScalp(extra), altered, INST, capital=100_000))
    assert all((t.entry_price - t.stop) * t.side > 0 for t in full.trades)
    assert {t.exit_reason for t in full.trades} <= {"stop", "target", "breakeven", "end_of_test"}
