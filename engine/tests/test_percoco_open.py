"""Percoco's New York open model: one story worked out by hand, its variations, and no look-ahead."""

from __future__ import annotations

import numpy as np
import pytest

from backtester import presets
from backtester.data import MARKETS
from backtester.engine import trade_rows
from backtester.strategies.percoco_open import PercocoOpen

from .test_engine import run
from .test_percoco_scalp import INST, leg, minute_bars, noisy

# 9:00 to 9:29: down to a swing low at 98, up to a swing high at 101. From 9:30: down through 98 to 97, then three
# rising candles. The third closes at 101.5, above 101, and leaves a gap from 97.6 to 99.4 (middle 98.5).
BEFORE = np.concatenate([[101.0], leg(101, 98, 19), leg(98, 101, 10)])
TURN = [100.5, 99.5, 98.5, 97.5, 97, 97.6, 99.4, 101.5]
MONDAY = "2026-10-05 13:00"  # 9:00 a.m. New York


def play(after, start=MONDAY, flip=False, **params):
    path = np.concatenate([BEFORE, TURN, after])
    s = PercocoOpen({"swing": 1, "sweep_of": "swing", "block_max": 10, **params})
    return run(s, minute_bars(200 - path if flip else path, start), INST, capital=100_000)


WIN = [100, 98.4, 99, 101, 103, 106]


def test_one_long_by_hand():
    t = play(WIN).trades[0]
    assert t.side == 1 and t.entry_price == pytest.approx(98.5)
    assert t.stop == pytest.approx(96.99)  # one tick below the order block, the last falling candle, whose low is 97
    assert t.exit_reason == "target" and t.exit_price == pytest.approx(98.5 + 4 * 1.51) and t.r == pytest.approx(4)


def test_shorts_mirror_longs():
    a, b = play(WIN).trades[0], play(WIN, flip=True).trades[0]
    assert b.side == -1 and b.entry_price == pytest.approx(101.5) and b.stop == pytest.approx(103.01) and b.net == pytest.approx(a.net)


def test_stop_and_gap_choices():
    assert play(WIN, block_max=1).trades[0].stop == pytest.approx(97.59)  # block too far: below the gap's own candle
    assert play(WIN, stop_at="sweep").trades[0].stop == pytest.approx(96.99)
    assert play([100, 97.5, 99, 106], pick="deepest", impact=0).trades[0].entry_price == pytest.approx(97.55)


def test_what_cancels_the_idea():
    assert not play(WIN, return_bars=2).trades  # three closes below 98 make it a real break
    assert not play(WIN, impact=6).trades  # no candle that strong
    # the order waits from 9:38 and price comes back at 9:41, the last minute of a 12-minute window
    assert play([101, 101, 100, 98.4, 106], minutes=12).trades and not play([101, 101, 100, 98.4, 106], minutes=11).trades
    assert not play(WIN, start="2026-10-03 13:00").trades  # Saturday
    assert not play(WIN, start="2026-11-26 14:00").trades  # Thanksgiving
    assert not play(WIN, start="2026-10-05 10:00").trades  # the same moves before 9:30


def test_breakeven_and_the_close_of_the_day():
    after = [100, 98.4, 99, 102, 98]
    assert play(after).trades[0].exit_reason == "breakeven" and play(after).trades[0].net == pytest.approx(0, abs=1e-6)
    late = play([100, 98.4, *[99.0] * 400]).trades[0]
    assert late.exit_reason == "session_end" and late.exit_ts == np.datetime64("2026-10-05T20:00", "ns").astype(np.int64)


def test_key_levels_only():
    # 98 is only a small swing here, because the evening before went down to 97.2; the drop to 97 sweeps that level
    evening = np.concatenate([[99.0], leg(99, 97.2, 30), leg(97.2, 101, 30)])
    path = np.concatenate([evening, BEFORE, TURN, WIN])
    r = run(PercocoOpen({"swing": 1, "sweep_of": "key", "block_max": 10}), minute_bars(path, "2026-10-05 11:59"), INST, capital=100_000)
    assert len(r.trades) == 1 and r.trades[0].entry_price == pytest.approx(98.5)
    assert not play(WIN, sweep_of="key", start="2026-10-05 13:00", minutes=5).trades


def test_previous_day_target():
    day = np.full(24 * 60, 108.0)
    day[600:] = 101  # yesterday's high is 108, farther than four times the risk
    path = np.concatenate([day, BEFORE, TURN, WIN, leg(106, 109, 6)])
    s = {"swing": 1, "sweep_of": "swing", "block_max": 10, "target_at": "previous_day"}
    t = run(PercocoOpen(s), minute_bars(path, "2026-10-05 13:00"), INST, capital=100_000).trades[-1]
    assert t.exit_reason == "target" and t.exit_price == pytest.approx(108)


@pytest.mark.parametrize("extra", [{}, {"sweep_of": "key", "stop_at": "sweep", "target_at": "previous_day"}])
def test_no_look_ahead_and_sane_trades(extra):
    b, p = noisy(), {"swing": 2, "impact": 0.5, "minutes": 240, **extra}
    full = run(PercocoOpen(p), b, INST, capital=100_000)
    cut = len(b) // 2 + 7
    altered = b.slice(0, len(b))
    for name in ("open", "high", "low", "close"):
        a = getattr(b, name).copy()
        a[cut:] *= 0.7
        setattr(altered, name, a)
    before = lambda r: [x for x in trade_rows(r.trades) if x["exit_ts"] < b.ts[cut]]  # noqa: E731
    assert len(before(full)) > 5
    assert before(full) == before(run(PercocoOpen(p), altered, INST, capital=100_000))
    for t in full.trades:
        i = int(np.searchsorted(b.ts, t.entry_ts))
        assert (t.entry_price - t.stop) * t.side > 0 and 570 < b.minute[i] < 570 + 240


def test_every_broker_has_costs_for_every_market():
    for b in presets.brokers():
        assert set(b["instruments"]) == set(MARKETS), b["id"]
