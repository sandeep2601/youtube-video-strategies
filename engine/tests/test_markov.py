"""The Markov signal against a plain rebuild of the published rule, trades by hand, and no look-ahead."""

from __future__ import annotations

import numpy as np
import pytest

from backtester.engine import Instrument, trade_rows
from backtester.export import _table
from backtester.hmm import hidden_labels
from backtester.strategies.markov import BEAR, BULL, SIDEWAYS, Markov, regime_labels, regime_signal

from .test_engine import daily, run, walk

FAST = {"window": 5, "threshold_pct": 1.0, "min_train": 60}


def test_labels_by_hand():
    close = np.array([100, 100, 106, 104, 100, 99.0])
    # two-day changes: +6%, +4%, -5.7%, -4.8%
    assert regime_labels(close, 2, 5).tolist() == [-1, -1, BULL, SIDEWAYS, BEAR, SIDEWAYS]


def test_signal_matches_a_daily_rebuild_of_the_matrix():
    close = walk(600, 11).close
    window, cut, train = 20, 3.0, 100
    lab = [2 if close[i] / close[i - window] - 1 > cut / 100 else 0 if close[i] / close[i - window] - 1 < -cut / 100 else 1
           for i in range(window, len(close))]
    got = regime_signal(close, window, cut, train)
    assert np.isnan(got[: window + train]).all()
    for t in range(train, len(lab)):
        past = lab[:t]  # the published test fits on the labels before day t, then reads day t's row
        nxt = [b for a, b in zip(past, past[1:]) if a == lab[t]]
        want = (nxt.count(2) - nxt.count(0)) / len(nxt) if nxt else 0.0
        assert got[window + t] == pytest.approx(want)


def scripted(signal, prices, params=None, inst=None, capital=10_000):
    """Trade a given signal on flat daily bars: open, high, low and close all equal the day's price."""
    s = Markov({"resize_pct": 25, **(params or {})})
    s._signal = lambda ctx, symbol: float(signal[ctx.completed_days(symbol)])
    return run(s, daily([(p, p, p, p) for p in prices]), inst, capital=capital)


def test_reversal_closes_and_opens_at_the_same_open():
    inst = Instrument("X", spread=1, leverage=100)
    r = scripted([0, 1, 1, -1, -1, 0, 0], [100, 100, 110, 120, 110, 100, 100], inst=inst)
    long, short = r.trades
    assert (long.side, long.lots, long.entry_price, long.exit_price) == (1, 100, 101, 120)
    assert long.net == pytest.approx(1900) and long.exit_reason == "signal_flip"
    # equity before the reversal is marked at the previous close: 10,000 + 100 x (110 - 101) = 10,900
    assert (short.side, short.entry_day, short.lots) == (-1, long.exit_day, 90.83)
    assert (short.entry_price, short.exit_price, short.exit_reason) == (120, 101, "signal_flat")
    assert r.stats["final_equity"] == pytest.approx(10_000 + 1900 + 19 * 90.83)


def test_resizes_only_when_far_from_the_target():
    r = scripted([0, 1, 0.9, 0.5, 0.5, 0.5], [100] * 6, {"sizing": "signal"})
    assert [(t.lots, t.exit_reason) for t in r.trades] == [(100, "resized"), (50, "end_of_test")]


def test_size_below_the_minimum_lot_is_reported_once():
    r = scripted([0, 1, 1, 1], [100] * 4, inst=Instrument("X", min_lot=500, lot_step=500))
    assert not r.trades and r.stats["TOO_SMALL"] == 1


def test_long_only_never_shorts_and_trades_have_no_r():
    bars = walk(700, 3, drift=0)
    both, long = run(Markov(FAST), bars), run(Markov({**FAST, "direction": "long"}), bars)
    assert {t.side for t in both.trades} == {1, -1} and {t.side for t in long.trades} == {1}
    assert all(np.isnan(t.r) for t in long.trades)


def test_hidden_labels_find_the_regimes_and_ignore_the_future():
    rng = np.random.default_rng(5)
    state = np.repeat([2, 1, 0] * 4, 60)
    ret = np.array([-0.02, 0.0, 0.02])[state] + rng.normal(0, 0.004, len(state))
    close = 100 * np.exp(np.r_[0, np.cumsum(ret)])
    lab = hidden_labels(close, 252)
    assert (lab[:252] == -1).all()
    assert (lab[253:] == state[252:]).mean() > 0.9
    changed = close.copy()
    changed[500:] *= np.linspace(1, 3, len(close) - 500)
    assert (hidden_labels(changed, 252)[:500] == lab[:500]).all() and (hidden_labels(close[:500], 252) == lab[:500]).all()


@pytest.mark.parametrize("extra", [{}, {"sizing": "signal"}, {"confirm": "agree"}])
def test_no_look_ahead(extra):
    bars, cut = walk(700, 2, drift=0), 450
    full = run(Markov({**FAST, **extra}), bars)
    altered = bars.slice(0, len(bars))
    for name in ("open", "high", "low", "close"):
        a = getattr(bars, name).copy()
        a[cut:] *= 0.5
        setattr(altered, name, a)
    day = int(bars.day[cut])
    before = lambda r: [{k: v for k, v in x.items() if k != "r"} for x in trade_rows(r.trades) if x["exit_day"] < day]  # noqa: E731
    assert len(before(full)) > 3 and before(full) == before(run(Markov({**FAST, **extra}), altered))


def test_reproduces_the_published_backtest_when_filled_at_the_signal_close():
    """No costs, daily resizing and opens equal to the previous close: the engine must give the published result."""
    bars = walk(700, 9, drift=0)
    bars.open[1:] = bars.close[:-1]
    bars.high[:], bars.low[:] = np.maximum(bars.high, bars.open), np.minimum(bars.low, bars.open)
    s = Markov(FAST)
    s.p["resize_pct"] = 0
    r = run(s, bars, Instrument("X", min_lot=1e-9, lot_step=1e-9, leverage=100))
    position = np.nan_to_num(np.sign(regime_signal(bars.close, 5, 1.0, 60)))[:-1]
    growth = np.prod(1 + position * (bars.close[1:] / bars.close[:-1] - 1))
    assert r.stats["final_equity"] == pytest.approx(10_000 * growth, rel=1e-6)


def test_exported_tables_show_a_dash_for_missing_values():
    assert "None" not in _table(["R"], [[None]]) and "–" in _table(["R"], [[None]])
