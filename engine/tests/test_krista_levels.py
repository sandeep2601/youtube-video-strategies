"""Fit Mom Trader's range setups: each one worked out by hand, the rules one by one, and no look-ahead."""

from __future__ import annotations

import numpy as np
import pytest

from backtester.bars import iso_to_day
from backtester.calendar_us import fed_days, news_days
from backtester.engine import trade_rows
from backtester.strategies.krista_levels import KristaLevels, value_area

from .test_engine import run
from .test_percoco_scalp import INST, leg, minute_bars, noisy

# 6:00 to 8:00 p.m. ranges from 100 to 120 and ends at 110
ASIA = np.concatenate([[110.0], leg(110, 100, 30), leg(100, 120, 50), leg(120, 110, 39)])
# a flat night at 110, then a first New York hour that dips to 100 and climbs to 120
YORK = np.concatenate([np.full(930, 110.0), leg(110, 100, 15), leg(100, 120, 45)])
EVENING = "2026-10-05 22:00"

BACK_TO_MIDDLE = [*leg(120, 113, 5), 111, 109.5, 111, 113, 114]  # touches 110 and closes at 114
DROP = [*leg(120, 101, 5), 99, 98, 99, 101, 102]  # below 100 and back inside
ASIA_DROP = [*leg(110, 101, 5), 99, 98, 99, 101, 102]
ASIA_BREAK = [*leg(110, 123, 5), 121, 119.5, 120.5, 122, 124]  # closes above 120, returns to it, holds


def play(before, after, start=EVENING, flip=False, volume=1.0, **params):
    path = np.concatenate([before, after])
    b = minute_bars(220 - path if flip else path, start)
    b.volume[:] = volume
    params = {"sessions": "asia" if len(before) == len(ASIA) else "ny", **params}
    return run(KristaLevels(params), b, INST, capital=100_000).trades


def test_ranges_end_on_the_hour():
    assert len(ASIA) == 120 and len(YORK) == 990


def test_continuation_by_hand():
    t = play(YORK, [*BACK_TO_MIDDLE, *leg(114, 121, 10)])[0]
    assert t.setup == "Continuation" and t.side == 1 and t.entry_price == pytest.approx(114) and t.stop == pytest.approx(109.49)
    assert t.exit_reason == "target" and t.exit_price == pytest.approx(120) and t.r == pytest.approx(6 / 4.51)
    assert t.lots == pytest.approx(400 / 4.51, abs=0.001)


def test_failed_auction_by_hand():
    t = play(YORK, [*DROP, *leg(102, 111, 10)])[0]
    assert t.setup == "Failed_auction" and t.entry_price == pytest.approx(102) and t.stop == pytest.approx(97.99)
    assert t.exit_price == pytest.approx(110) and t.r == pytest.approx(8 / 4.01)


def test_asia_by_hand():
    fade = play(ASIA, [*ASIA_DROP, *leg(102, 111, 10)])[0]
    assert fade.setup == "Asia_failed_break" and fade.stop == pytest.approx(97.99) and fade.exit_price == pytest.approx(110)
    join = play(ASIA, [*ASIA_BREAK, *leg(124, 140, 10)])[0]
    assert join.setup == "Asia_retest" and join.entry_price == pytest.approx(124) and join.stop == pytest.approx(119.49)
    assert join.exit_price == pytest.approx(124 + 3 * 4.51) and join.r == pytest.approx(3)


@pytest.mark.parametrize("before, after", [(YORK, BACK_TO_MIDDLE), (YORK, DROP), (ASIA, ASIA_DROP), (ASIA, ASIA_BREAK)])
def test_shorts_mirror_longs(before, after):
    after = [*after, *leg(after[-1], 145, 30)]
    a, b = play(before, after)[0], play(before, after, flip=True)[0]
    assert b.side == -a.side and b.setup == a.setup and b.entry_price == pytest.approx(220 - a.entry_price)
    assert b.stop == pytest.approx(220 - a.stop) and b.net == pytest.approx(a.net)


def test_continuation_needs_every_part():
    after = [*BACK_TO_MIDDLE, 115]
    assert play(YORK, after) and not play(YORK, after, setups="fade")
    assert not play(YORK, after, near=1)  # VWAP is about a point from the midpoint
    assert play(YORK, after, near=1, vwap=False)
    assert not play(YORK, after, volume=0) and play(YORK, after, volume=0, vwap=False)  # no volume, no VWAP
    assert not play(YORK, after, min_reward=1.5)
    assert not play(YORK, [*leg(120, 113, 5), 112, 111, 112, 113, 114, 115])  # never returned to the midpoint
    down = np.concatenate([np.full(930, 110.0), leg(110, 120, 15), leg(120, 100, 35), leg(100, 108, 10)])
    rally = [*leg(108, 118, 5), *leg(118, 113, 5), *after[5:]]  # comes back from above although the hour pointed down
    assert not play(down, rally) and play(down, rally, bias="any", vwap=False)


def test_the_turn_must_come_in_time_and_with_a_good_close():
    late = [*leg(120, 101, 5), *[98] * 35, 101, 102, 102, 102, 102, 102]
    assert not play(YORK, late, setups="fade") and play(YORK, late, setups="fade", turn_minutes=60)
    weak = [*leg(120, 101, 5), 98, 100, 108, 104, 102, 102]  # closes at 102 in a candle from 98 to 108
    assert not play(YORK, weak, setups="fade", min_reward=0) and play(YORK, weak, setups="fade", min_reward=0, close_part=100)


def test_an_asia_break_needs_a_close_first():
    wick = [118, 121, 123, 119, 118, 119, 119, 120.5, 121, 122, 122]  # the first candle only pokes above 120
    assert not play(ASIA, wick, setups="join")


def test_hours_and_days():
    assert not play(YORK, [*[115.0] * 260, *BACK_TO_MIDDLE, 115])  # 3:00 p.m. or later
    lunch = [*[115.0] * 90, *BACK_TO_MIDDLE, 115]
    assert play(YORK, lunch, vwap=False) and not play(YORK, lunch, vwap=False, lunch=True)
    news = "2026-10-13 22:00"  # the evening before the October 14 CPI report
    assert not play(YORK, [*DROP, 103], start=news) and play(YORK, [*DROP, 103], start=news, news=False)
    assert play(ASIA, [*ASIA_DROP, 103], start=news)  # Asia is traded
    assert not play(ASIA, [*ASIA_DROP, 103], start="2026-11-25 23:00")  # Thanksgiving
    open_trade = play(YORK, [*DROP, *[103] * 400])[0]
    assert open_trade.exit_reason == "session_end" and (open_trade.exit_ts // 60_000_000_000 - 22 * 60) % 1440 == 1320


def test_two_losses_end_the_day():
    again = [*DROP, 97, 95, 94, 96, 102.5]  # stopped out, and the next failed break has already closed back inside
    more = [*again, 93, 92, 91, 95, 103, 90, 90, 90, 90, 90]
    kw = {"setups": "fade", "min_reward": 0}
    assert len(play(YORK, more, max_losses=9, **kw)) == 3
    trades = play(YORK, more, **kw)
    assert len(trades) == 2 and all(t.net < 0 for t in trades)


def test_earlier_levels():
    after = [*DROP, 103]
    assert not play(YORK, after, key=True, near=5)  # nothing earlier is known on the first day
    night = YORK.copy()
    night[500:520] = 98.5  # London low, just under the first-hour low
    assert play(night, after, key=True, near=5)


def test_value_area():
    price = np.array([10.0, 11, 12, 13, 14])
    low, busiest, high = value_area(price + 0.99, price, np.array([1.0, 2, 10, 2, 1]), rows=5)
    assert low == pytest.approx(12, abs=0.02) and high == pytest.approx(14, abs=0.02)  # of two equal neighbors, the upper one joins
    assert busiest == pytest.approx(12.5, abs=0.02) and high - low == pytest.approx(2, abs=0.02)
    assert value_area(price, price, np.zeros(5)) is None


def test_fed_days_are_separate_from_morning_news():
    assert len(fed_days()) == 40 and iso_to_day("2026-10-28") in fed_days() and iso_to_day("2026-10-28") not in news_days()


def test_times_must_be_in_order():
    for wrong in ({"ny_last": "10:00"}, {"ny_flat": "14:00"}, {"asia_last": "19:00"}, {"asia_flat": "22:00"}):
        with pytest.raises(ValueError):
            KristaLevels(wrong)


@pytest.mark.parametrize("extra", [{}, {"key": True, "near": 60, "candle": "1"}, {"candle": "15", "bias": "any", "vwap": False, "volume": 0.8}])
def test_no_look_ahead_and_sane_trades(extra):
    b = noisy()
    b.volume[:] = 1 + np.arange(len(b)) % 7
    extra = {"max_losses": 20, **extra}
    full = run(KristaLevels(extra), b, INST, capital=100_000)
    cut = len(b) // 2 + 7
    altered = b.slice(0, len(b))
    for name in ("open", "high", "low", "close", "volume"):
        a = getattr(b, name).copy()
        a[cut:] *= 0.7
        setattr(altered, name, a)
    before = lambda r: [x for x in trade_rows(r.trades) if x["exit_ts"] < b.ts[cut]]  # noqa: E731
    assert len(before(full)) > 5
    assert before(full) == before(run(KristaLevels(extra), altered, INST, capital=100_000))
    for t in full.trades:
        assert (t.entry_price - t.stop) * t.side > 0
