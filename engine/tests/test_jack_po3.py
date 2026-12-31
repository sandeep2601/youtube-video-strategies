"""JackTrades' 4-hour wick: one long worked out by hand, its variations, the direction rules, and no look-ahead."""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pytest

from backtester.engine import trade_rows
from backtester.strategies.jack_po3 import Idea, JackPo3

from .test_engine import run
from .test_percoco_scalp import INST, leg, minute_bars, noisy

# From 6:00 p.m.: up from 100 to 110 by 6:00 a.m.; that 4-hour candle dips to 108, peaks at 112 at 9:30 and ends at 110.
NIGHT = np.concatenate([[100.0], leg(100, 110, 719), leg(110, 108, 40), leg(108, 112, 170), leg(112, 110, 30)])
# 10:00 on: a first bounce at 108.5, then the sweep of 108 down to 107. The run of falling candles starts at 109, and the
# third rising candle closes above it at 110.2, leaving gaps behind.
WICK = [109.5, 109, 108.5, 109, 108.2, 107.5, 107, 107.6, 109, 110.2]
EVENING = "2026-10-05 22:00"


def play(after, wick=WICK, start=EVENING, flip=False, **params):
    path = np.concatenate([NIGHT, wick, after])
    s = JackPo3({"liquidity": "sweep", **params})
    return run(s, minute_bars(220 - path if flip else path, start), INST, capital=100_000)


WIN = [111, 112.5, 113]


def test_story_starts_at_ten():
    assert len(NIGHT) == 960


def test_one_long_by_hand():
    t = play(WIN).trades[0]
    assert t.side == 1 and t.entry_price == pytest.approx(110.2) and t.stop == pytest.approx(106.99)
    assert t.exit_reason == "target" and t.exit_price == pytest.approx(112)  # the high of the 30 minutes before 10:00
    assert t.r == pytest.approx(1.8 / 3.21)


def test_shorts_mirror_longs():
    a, b = play(WIN).trades[0], play(WIN, flip=True).trades[0]
    assert b.side == -1 and b.entry_price == pytest.approx(109.8) and b.stop == pytest.approx(113.01) and b.net == pytest.approx(a.net)


def test_the_wick_must_take_liquidity():
    shallow = [110.1, 109, 108.5, 109.6, 110.4]  # turns before reaching 108
    assert not play(WIN, wick=shallow).trades
    assert play(WIN, wick=shallow, liquidity="gap").trades  # but it did touch a gap on the larger charts


def test_only_the_wick_itself_can_take_liquidity():
    s, idea = JackPo3(), Idea(None, 110, [])
    s._read(idea, (109, 109, 107, 108), [], False)
    s._read(idea, (108, 109, 107.5, 109), [107.8], True)  # a level and a gap taken by a later, higher dip
    assert not idea.ready and idea.low == 107
    s._read(idea, (109, 109, 106, 107), [106.5], False)
    assert idea.ready and idea.taken == 106.5


def test_choices():
    early = play(WIN, entry="predictive").trades[0]
    assert early.entry_price == pytest.approx(109) and early.stop == pytest.approx(106.99)  # first close above 108
    t = play([111, 120, 121], target_at="multiple", reward_risk=2).trades[0]
    assert t.exit_price == pytest.approx(110.2 + 2 * 3.21)
    assert not play(WIN, min_reward=0.6).trades and play(WIN, min_reward=0.55).trades
    assert not play(WIN, window=10).trades and play(WIN, window=15).trades
    assert not play(WIN, start="2026-11-25 23:00").trades  # Thanksgiving


def test_a_broken_gap_does_not_count():
    start = [(107.5, 107.5, 107, 107), (107, 108.2, 107, 108.2), (108.2, 108.4, 107.8, 108.4)]  # leaves a gap from 107.5 to 107.8
    s = JackPo3()
    confirmed = lambda *more: s._confirmed(Idea(None, 110, [], low=107, at=0, bars=[*start, *more]))  # noqa: E731
    assert confirmed()
    assert confirmed((108.4, 108.4, 107.4, 107.6), (107.6, 108.6, 107.6, 108.6))  # dipped through it but closed inside
    assert not confirmed((108.4, 108.4, 107.4, 107.4), (107.4, 108.6, 107.4, 108.6))  # closed beyond it


def test_closes_when_the_four_hour_candle_ends():
    t = play([110.5] * 300).trades[0]
    assert t.exit_reason == "session_end" and t.exit_ts == np.datetime64("2026-10-06T18:00", "ns").astype(np.int64)


def test_direction_rules():
    def bias(how, price, day_open=100.0, **days):
        s = JackPo3({"bias": how})
        d = SimpleNamespace(**{k: np.array(v, dtype=float) for k, v in days.items()})
        ctx = SimpleNamespace(days=lambda _: (d, len(d.close) if days else 0))
        return s._bias(ctx, "X", SimpleNamespace(day_open=day_open), price)

    assert bias("day", 101) == 1 and bias("day", 99) == -1 and bias("day", 100) == 0 and bias("both", 1) == 2
    two = lambda high, low, close, open_=10.0: {"open": [10, open_], "high": [12, high], "low": [8, low], "close": [10, close]}  # noqa: E731
    assert bias("previous", 0, **two(13, 9, 12.5)) == 1 and bias("previous", 0, **two(11, 7, 7.5)) == -1  # closed beyond
    assert bias("previous", 0, **two(13, 9, 11)) == -1 and bias("previous", 0, **two(11, 7, 9)) == 1  # failed break
    assert bias("previous", 0, **two(11, 9, 10.5)) == 1 and bias("previous", 0, **two(13, 7, 9.5)) == -1  # its own color
    assert bias("trend", 11, close=[10] * 20) == 1 and bias("trend", 9, close=[10] * 20) == -1 and bias("trend", 9, close=[10] * 19) == 0


@pytest.mark.parametrize("extra", [{}, {"sessions": "all", "bias": "both", "entry": "predictive", "target_at": "multiple", "max_trades": 3},
                                   {"sessions": "ny_pm", "bias": "previous", "liquidity": "gap"}])
def test_no_look_ahead_and_sane_trades(extra):
    b = noisy()
    full = run(JackPo3(extra), b, INST, capital=100_000)
    cut = len(b) // 2 + 7
    altered = b.slice(0, len(b))
    for name in ("open", "high", "low", "close"):
        a = getattr(b, name).copy()
        a[cut:] *= 0.7
        setattr(altered, name, a)
    before = lambda r: [x for x in trade_rows(r.trades) if x["exit_ts"] < b.ts[cut]]  # noqa: E731
    assert len(before(full)) > 5
    assert before(full) == before(run(JackPo3(extra), altered, INST, capital=100_000))
    for t in full.trades:
        assert (t.entry_price - t.stop) * t.side > 0 and t.exit_ts - t.entry_ts <= 4 * 3600 * 10**9
