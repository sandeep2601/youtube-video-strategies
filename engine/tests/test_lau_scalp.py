"""Candace Lau's scalp: one London long worked out by hand, its rules one by one, and no look-ahead."""

from __future__ import annotations

import numpy as np
import pytest

from backtester.engine import trade_rows
from backtester.strategies.lau_scalp import KEEP, LauScalp, add, take

from .test_engine import run
from .test_percoco_scalp import INST, leg, minute_bars, noisy

# From 6:00 p.m.: Asia ranges from 120 down to 100, then a swing high at 110 at 12:40 a.m. and 104 at 2:00 a.m.
NIGHT = np.concatenate([[110.0], leg(110, 120, 119), leg(120, 100, 120), leg(100, 106, 120), leg(106, 110, 40), leg(110, 104, 80)])
# The run below 100 leaves falling gaps from 104 to 102, 102 to 99 and 99 to 98.5. The candle to 101 closes through the last one.
TURN = [102, 99, 98, 98.5, 101]
WIN = [103, 105, 107, 109, 111, 112]
EVENING = "2026-10-05 22:00"


def play(after=WIN, turn=TURN, start=EVENING, flip=False, night=NIGHT, inst=INST, **params):
    path = np.concatenate([night, turn, after])
    s = LauScalp({"scale_stops": False, **params})
    return run(s, minute_bars(220 - path if flip else path, start), inst, capital=100_000)


def test_story_reaches_two_in_the_morning():
    assert len(NIGHT) == 480


def test_one_long_by_hand():
    t = play().trades[0]
    assert t.side == 1 and t.setup == "London" and t.entry_price == pytest.approx(101) and t.stop == pytest.approx(97.99)
    assert t.exit_reason == "target" and t.exit_price == pytest.approx(110)  # the nearest untouched high that pays 1:2
    assert t.r == pytest.approx(9 / 3.01) and t.lots == pytest.approx(1000 / 3.01, abs=0.001)


def test_shorts_mirror_longs():
    a, b = play().trades[0], play(flip=True).trades[0]
    assert b.side == -1 and b.entry_price == pytest.approx(119) and b.stop == pytest.approx(122.01) and b.net == pytest.approx(a.net)


def test_the_setup_needs_every_part():
    assert not play(turn=[102, 101, 100.5, 101, 103]).trades  # never went below 100
    assert not play(turn=[102, 99, 98, 98.5, 98.9], after=[98.9] * 9).trades  # closed inside the gap
    assert not play(strength=10).trades  # the candle is not strong enough
    assert not play(london_stop=3).trades and play(london_stop=3.02).trades  # "that is not the entry point"
    assert not play(min_reward=8).trades  # nothing untouched is that far away
    assert not play(sessions="ny").trades
    assert play(night=NIGHT[:-4]).trades  # swept at 1:57 a.m., entered at 2:01
    assert not play(night=NIGHT[:-10]).trades  # the turn itself came before 2:00 a.m.
    assert not play(start="2026-11-25 23:00").trades  # Thanksgiving


def test_stops_scale_with_the_price():
    assert not play(scale_stops=True).trades  # 25 points at 30,000 is 0.08 at 100
    assert play(scale_stops=True, london_stop=500, min_reward=2).trades == [] and 500 * 101 / 30_000 < 3.01


def test_choices():
    early = play(entry="early", strength=0, turn=[102, 99, 98, 98.5, 98.8], after=[101, *WIN]).trades[0]
    assert early.entry_price == pytest.approx(98.8) and early.stop == pytest.approx(97.99)
    retest = play(entry="retest", after=[100, 98.8, 101, 105, 111]).trades[0]
    assert retest.entry_price == pytest.approx(99) and retest.exit_price == pytest.approx(110)
    assert not play(entry="retest").trades  # price never came back
    be = play(after=[103, 105, 106, 105, 104, 103.5, 104.5, 105.5, 106.5, 104, 100], protect="breakeven").trades[0]
    assert be.exit_reason == "breakeven" and be.net == pytest.approx(0, abs=1e-6)


def test_stop_follows_the_last_small_swing():
    path = [103, 105, 106, 105, 104, 103.5, 104.5, 105.5, 106.5, 104, 100]  # takes the high at 106 after a low at 103.5
    t = play(after=path).trades[0]
    assert t.exit_reason == "trailing_stop" and t.exit_price == pytest.approx(103.49) and t.stop == pytest.approx(97.99)
    assert play(after=[*path, 97], protect="off").trades[0].exit_reason == "stop"


def test_time_limit():
    t = play(after=[102] * 90, max_hold=15).trades[0]
    assert t.exit_reason == "time_exit" and t.exit_ts - t.entry_ts == 15 * 60 * 10**9


def test_the_day_ends_at_its_loss_or_profit_limit():
    again = [97, *leg(97, 104, 16), 102, 99, 96, 96.5, 99.5, 101, 106, 111]  # stopped out, then the same setup below 97
    assert len(play(after=again, daily_loss=0, daily_target=0, discount=False).trades) == 2
    assert len(play(after=again, daily_loss=0.5, daily_target=0, discount=False).trades) == 1
    s = LauScalp({"daily_loss": 2, "daily_target": 3})
    done = lambda equity: s._done(type("C", (), {"equity": equity}), type("M", (), {"start_equity": 100_000.0}))  # noqa: E731
    assert not done(98_001) and done(98_000) and not done(102_999) and done(103_000)


def test_levels_are_used_once():
    levels = []
    for x in (5, 3, 4):
        add(levels, x)
    assert levels == [3, 4, 5] and take(levels, 3.5) and levels == [3] and not take(levels, 3)
    for x in range(100, 100 + KEEP + 5):
        add(levels, x)
    assert len(levels) == KEEP and levels[-1] == 100 + KEEP + 4


@pytest.mark.parametrize("extra", [{}, {"entry": "retest", "pools": "clear", "protect": "breakeven", "bias": "trend"},
                                   {"entry": "early", "discount": False, "strength": 0, "levels": "key", "daily_loss": 0, "daily_target": 0}])
def test_no_look_ahead_and_sane_trades(extra):
    b = noisy()
    extra = {"london_stop": 300, "ny_stop": 300, "swing": 5, **extra}
    full = run(LauScalp(extra), b, INST, capital=100_000)
    cut = len(b) // 2 + 7
    altered = b.slice(0, len(b))
    for name in ("open", "high", "low", "close"):
        a = getattr(b, name).copy()
        a[cut:] *= 0.7
        setattr(altered, name, a)
    before = lambda r: [x for x in trade_rows(r.trades) if x["exit_ts"] < b.ts[cut]]  # noqa: E731
    assert len(before(full)) > 5
    assert before(full) == before(run(LauScalp(extra), altered, INST, capital=100_000))
    for t in full.trades:
        assert (t.entry_price - t.stop) * t.side > 0 and t.exit_ts - t.entry_ts <= 3600 * 10**9
