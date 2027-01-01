"""Patrick Nill's zones: one zone by hand, one trade of each kind by hand, the filters, and no look-ahead."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from backtester.bars import Bars
from backtester.engine import Instrument, trade_rows
from backtester.strategies.nill_zones import Draft, NillZones

from .test_engine import run
from .test_percoco_scalp import noisy

INST = Instrument("X", contract_size=1, min_lot=0.001, lot_step=0.001, tick_size=0.01, leverage=1000)
WARM = 22 * 96  # quiet days that move between 110 and 120, so a day's range is 10
OPEN = {"first": "00:00", "last": "23:59", "pause": False, "trend": 500, "age": 8}


def leg(a, b, n):
    return np.linspace(a, b, n + 1)[1:]


# a rally from 110 to 130, back to 126, and a return to 130: a zone from 126 to 130, ready on the last bar
ZONE = np.concatenate([leg(115, 110, 5), leg(110, 130, 10), leg(130, 126, 4), leg(126, 130, 4)])
READY = WARM + len(ZONE) - 1


def chart(after, flip=False, drift=0.0):
    """Each bar opens at the last close, with no extra wick."""
    path = np.r_[115 + 5 * np.sin(np.arange(WARM) * 2 * np.pi / 96), ZONE, np.asarray(after, dtype=float)]
    path[:WARM] += np.linspace(-drift, 0, WARM)
    if flip:
        path = 300 - path
    o = np.r_[path[0], path[:-1]]
    idx = pd.date_range("2026-03-02 22:00", periods=len(path), freq="15min", tz="UTC")
    return Bars.from_frame("X", "15m", pd.DataFrame({"open": o, "high": np.maximum(o, path), "low": np.minimum(o, path), "close": path}, index=idx))


def play(after, flip=False, **params):
    b = chart(after, flip)
    r = run(NillZones({**OPEN, **params}), b, INST, capital=100_000)
    return [t for t in r.trades if t.entry_ts > b.ts[READY]], b, r


def test_a_zone_needs_three_touches_and_stays_small():
    d = Draft(0, 110, 130)
    assert all(d.add(h, low, c, 0.5) for h, low, c in [(130, 128, 128), (128, 126, 126)]) and d.touches == 1
    assert d.add(128.5, 126.5, 128.5, 0.5) and d.touches == 2  # the pullback has turned
    assert d.add(129.7, 128, 129, 0.5) and d.touches == 3  # within 10% of the top
    assert (d.top, d.bottom) == (130, 126)
    assert d.add(130.3, 129, 129.5, 0.5) and d.top == 130.3  # a wick widens it
    assert not Draft(0, 110, 130).add(130, 119, 119, 0.5)  # more than half of the move is no pause
    assert not d.add(132, 129, 132, 0.5)  # a close well above: the move went on


def test_range_long_by_hand():
    t = play(np.r_[leg(130, 126, 4), leg(126, 130.5, 5)])[0][0]
    assert t.setup == "Range" and t.side == 1 and t.entry_price == pytest.approx(126)
    assert t.stop == pytest.approx(126 - 0.2 * 4) and t.exit_reason == "target" and t.exit_price == pytest.approx(130)
    assert t.r == pytest.approx(5) and t.lots == pytest.approx(500 / 0.8)
    lost = play(np.r_[leg(130, 126, 4), leg(126, 124, 2), [126, 124, 126]], setups="range")[0]
    assert len(lost) == 1 and lost[0].exit_reason == "stop"  # no second trade before price returns to the other half


def test_breakouts_by_hand():
    t = play([131, 132, 131, 130, 135, 140, 151])[0][0]
    assert t.setup == "Breakout" and t.side == 1 and t.entry_price == pytest.approx(130)  # the limit at the edge
    assert t.stop == pytest.approx(126 - 0.05 * 4) and t.exit_reason == "target"
    assert t.exit_price == pytest.approx(150)  # the 20-point move, copied
    assert not play([131, 132, 133, 140, 151])[0]  # no return to the edge, no fill
    assert not play([131, 132, 133, 140, 155], breakout_entry="market")[0]  # from 132 the reward is only 2.9 times the risk
    now = play([131, 132, 133, 140, 155], breakout_entry="market", reward=2)[0][0]
    assert now.entry_price == pytest.approx(132) and now.exit_price == pytest.approx(150)
    assert not play([131, 131, 131, 131, 130.5], setups="breakout")[0]  # never confirmed
    down = play([128, 125, 124, 125, 126, 120, 109], setups="breakout")[0][0]
    assert down.side == -1 and down.entry_price == pytest.approx(126) and down.stop == pytest.approx(130.2)
    assert down.exit_price == pytest.approx(110)  # where the rally began


def test_failed_break_by_hand():
    path = [128, 125.5, 126.5, 127, 140, 151]
    t = play(path, setups="reclaim")[0][0]
    assert t.setup == "Failed_break" and t.side == 1 and t.entry_price == pytest.approx(126.5)
    assert t.stop == pytest.approx(125.5 - 0.2) and t.exit_price == pytest.approx(150)
    up = [130.5, 129.5, 129, 120, 109]
    assert not play(up, setups="reclaim")[0]
    short = play(up, setups="reclaim", reclaim_sides="both")[0][0]
    assert short.side == -1 and short.stop == pytest.approx(130.7) and short.exit_price == pytest.approx(110)


@pytest.mark.parametrize("after", [np.r_[leg(130, 126, 4), leg(126, 130.5, 5)], [131, 132, 131, 130, 135, 140, 151], [128, 125, 124, 125, 126, 120, 109]])
def test_zones_after_a_drop_mirror_zones_after_a_rally(after):
    a, b = play(after)[0][0], play(after, flip=True)[0][0]
    assert b.side == -a.side and b.setup == a.setup and b.entry_ts == a.entry_ts
    assert b.stop == pytest.approx(300 - a.stop) and b.net == pytest.approx(a.net)


def test_stop_follows_a_new_zone():
    new = np.r_[[131, 132, 131, 130], leg(130, 145, 10), leg(145, 142, 4), leg(142, 145, 4), [143, 141, 140]]
    t, still = play(new)[0][0], play(new, trail=False)[0][0]
    assert t.exit_reason == "trail" and t.exit_price == pytest.approx(142 - 0.05 * 3)
    assert still.exit_reason == "end_of_test"


@pytest.mark.parametrize("params", [{"reward": 10}, {"move": 300}, {"widest": 15}, {"age": 30}, {"setups": "range"}])
def test_filters_block_the_breakout(params):
    after = [131, 132, 131, 130, 135, 140, 151]
    assert play(after)[0] and not play(after, **params)[0]


def test_entry_hours_and_daily_losses():
    after = [131, 132, 131, 130, 135, 140, 151]
    trades, b, _ = play(after)
    minute = int(b.minute[np.searchsorted(b.ts, trades[0].entry_ts)])
    clock = lambda m: f"{m // 60:02d}:{m % 60:02d}"  # noqa: E731
    assert not play(after, first=clock(minute + 60))[0]
    assert play(after, last=clock(minute + 15))[0]
    with pytest.raises(ValueError):
        NillZones({"first": "12:00", "last": "11:00"})
    # the range trade loses, so with no further loss allowed the later failed break is skipped
    path = [*leg(130, 126, 4), 125, 126.5, 127, 128]
    both, _, r = play(path)
    assert [t.setup for t in both] == ["Range", "Failed_break"] and both[0].net < 0
    earlier = sum(t.net < 0 and t.exit_day == both[0].exit_day for t in r.trades if t.id < both[0].id)
    assert [t.setup for t in play(path, max_losses=earlier + 1)[0]] == ["Range"]


def test_stands_aside_after_a_two_week_trend():
    b = chart([131, 132, 131, 130, 135, 140, 151], drift=20)  # about 9 points, or 8%, in ten days
    count = lambda trend: len([t for t in run(NillZones({**OPEN, "trend": trend}), b, INST, capital=100_000).trades if t.entry_ts > b.ts[READY]])  # noqa: E731
    assert count(6) == 0 and count(12) == 1


def test_chart_shows_the_traded_zone():
    trades, b, r = play([131, 132, 131, 130, 135, 140, 151])
    row = next(x for x in trade_rows(r.trades) if x["id"] == trades[0].id)
    top, bottom = (x["values"] for x in NillZones(OPEN).trade_lines(b, row))
    assert top[-1] == pytest.approx(130) and bottom[-1] == pytest.approx(126) and np.isnan(top[READY - 9]) and not np.isnan(top[READY - 8])


@pytest.mark.parametrize("extra", [{}, {"breakout_entry": "market", "reclaim_sides": "both", "age": 16, "move": 50}])
def test_no_look_ahead_and_sane_trades(extra):
    m = noisy(260_000)
    at = np.arange(0, len(m), 15)
    b = Bars.from_frame("X", "15m", pd.DataFrame(
        {"open": m.open[at], "high": np.maximum.reduceat(m.high, at), "low": np.minimum.reduceat(m.low, at), "close": m.close[np.r_[at[1:], len(m)] - 1]},
        index=pd.to_datetime(m.ts[at], utc=True)))
    extra = {**OPEN, **extra}
    full = run(NillZones(extra), b, INST, capital=100_000)
    cut = len(b) * 3 // 4 + 7
    altered = b.slice(0, len(b))
    for name in ("open", "high", "low", "close"):
        a = getattr(b, name).copy()
        a[cut:] *= 0.7
        setattr(altered, name, a)
    before = lambda r: [x for x in trade_rows(r.trades) if x["exit_ts"] < b.ts[cut]]  # noqa: E731
    assert len(before(full)) > 5
    assert before(full) == before(run(NillZones(extra), altered, INST, capital=100_000))
    assert all((t.entry_price - t.stop) * t.side > 0 for t in full.trades)
    assert {t.exit_reason for t in full.trades} <= {"stop", "trail", "target", "end_of_test"}
