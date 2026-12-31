"""Fair Pricing: trades by hand on 1-minute bars, no look-ahead, the news calendar and the MT5 server clock."""

from __future__ import annotations

from datetime import UTC, datetime

import numpy as np
import pandas as pd
import pytest

from backtester.bars import Bars, iso_to_day
from backtester.calendar_us import exchange_holidays, news_days
from backtester.data import clock_gaps, european_weeks, server_to_utc
from backtester.engine import Instrument, trade_rows
from backtester.strategies.fair_pricing import Chart, FairPricing

from .test_engine import run

INST = Instrument("X", contract_size=10, min_lot=0.01, lot_step=0.01, leverage=1000)
FLAT = (1000, 1000.5, 999.5, 1000)


def day_bars(rows: dict[str, tuple], date="2026-10-06", first="08:00", last="16:10", base=FLAT):
    """One session of 1-minute bars. Minutes that are not listed repeat the previous close with a tiny range."""
    idx = pd.date_range(f"{date} {first}", f"{date} {last}", freq="min", tz="America/New_York")
    out, close = [], base[3]
    for t in idx:
        o, h, low, c = rows.get(t.strftime("%H:%M"), (close, close + 0.5, close - 0.5, close))
        out.append((o, h, low, c))
        close = c
    return pd.DataFrame(out, columns=["open", "high", "low", "close"], index=idx, dtype=float)


def bars(*frames):
    return Bars.from_frame("X", "1m", pd.concat(frames))


def play(rows, params=None, inst=INST, **kw):
    return run(FairPricing(params), bars(day_bars(rows, **kw)), inst, capital=100_000)


# a swing high at 1,005 before the open, then a 9:30 candle that closes through it
SWING = {"09:10": (1000, 1005, 999.5, 1000)}


def test_continuation_by_hand():
    r = play({**SWING, "09:30": (1000, 1012, 999, 1010), "09:31": (1010, 1020, 1009, 1015), "09:32": (1015, 1060, 1014, 1050)})
    t = r.trades[0]
    assert (t.setup, t.side, t.entry_price, t.stop, t.exit_price, t.exit_reason) == ("continuation", 1, 1010, 985, 1048, "target")
    # 1% of 100,000 over a 25-point stop at $10 a point is 4 lots; 38 points win 1,520
    assert t.lots == 4 and t.net == pytest.approx(1520)


def test_no_continuation_without_a_break_of_structure():
    assert not play({**SWING, "09:30": (1000, 1004.9, 999, 1004)}).trades


def test_wide_opening_candle_doubles_the_points_and_halves_the_size():
    r = play({**SWING, "09:30": (1000, 1031, 999, 1030), "09:31": (1030, 1031, 979, 985)})
    t = r.trades[0]
    assert (t.lots, t.stop, t.exit_reason) == (2, 980, "stop") and t.net == pytest.approx(-1000)


def test_reversion_after_a_displacement_and_the_room_rule():
    # drop to 960, a small red candle, then a larger green one closing above its wick: 40 points of room back to 1,000
    drop = {"09:35": (1000, 1000, 959, 960), "09:36": (960, 960.5, 957, 958), "09:37": (958, 963, 957.5, 962)}
    r = play(drop, {"signal": "displacement"})
    t = r.trades[0]
    assert (t.setup, t.side, t.entry_price, t.stop) == ("reversion", 1, 962, 937)
    assert not play(drop, {"signal": "displacement", "room_pct": 101}).trades  # 38 points of room for a 38-point target
    assert not play({**drop, "09:36": (958, 960.5, 957, 960)}, {"signal": "displacement"}).trades  # same color before it


def test_funded_bracket_picks_the_widest_stop_that_fits():
    s = FairPricing({"bracket": "funded"})
    chart = Chart()
    assert s._bracket(chart, 90) == (75, 112.5) and s._bracket(chart, 89) == (50, 75)
    assert s._bracket(chart, 30) == (25, 37.5) and s._bracket(chart, 29) is None


def saw(start, n, step=3):
    """Displacements that keep losing: price falls away from the fair price in steps with a green push each time."""
    rows, p, t = {}, 900.0, pd.Timestamp(f"2026-10-06 {start}")
    for _ in range(n):
        for o, h, low, c in ((p, p, p - 2, p - 1), (p - 1, p + 1, p - 1.5, p + 0.5), (p + 0.5, p + 0.6, p - 30, p - 29)):
            rows[t.strftime("%H:%M")] = (o, h, low, c)
            t += pd.Timedelta(minutes=1)
        p -= 29
    return rows


def test_three_losses_end_the_session_and_the_afternoon_starts_fresh():
    rows = {"09:35": (1000, 1000, 899, 900), **saw("09:36", 6), **saw("14:05", 6)}
    p = {"signal": "displacement"}
    r = play(rows, p)
    assert [t.exit_reason for t in r.trades] == ["stop"] * 3
    both = play(rows, {**p, "sessions": "both"})
    minute = [pd.Timestamp(t.entry_ts, tz="UTC").tz_convert("America/New_York").hour for t in both.trades]
    assert minute == [9] * 3 + [14] * 3
    assert len(play(rows, {**p, "max_losses": 5}).trades) == 5


def test_leftover_trades_close_at_the_chosen_time_and_on_early_closes():
    rows = {**SWING, "09:30": (1000, 1012, 999, 1010)}
    t = play(rows).trades[0]
    assert (t.exit_reason, pd.Timestamp(t.exit_ts, tz="UTC").tz_convert("America/New_York").strftime("%H:%M")) == ("session_end", "16:00")
    short = bars(day_bars(rows, last="12:59"), day_bars({}, date="2026-10-07"))
    assert [x.exit_day for x in run(FairPricing(), short, INST, capital=100_000).trades] == [iso_to_day("2026-10-06")]


def test_news_day_moves_the_fair_price_once_price_returns():
    # CPI day: 1,000 before 8:30, a spike to 1,100, the cash open at 1,100, then back through 1,000 at 9:50
    rows = {"08:30": (1000, 1101, 1000, 1100), "09:50": (1100, 1100, 995, 996)}
    day = bars(day_bars(rows, date="2026-10-14"))
    at = {m: i for i, m in enumerate(day.minute)}
    fair = FairPricing().bar_lines(day)[0]["values"]
    assert np.isnan(fair[at[569]]) and fair[at[570]] == 1100 and fair[at[589]] == 1100 and fair[at[590]] == 1000
    assert FairPricing({"news": False}).bar_lines(day)[0]["values"][at[590]] == 1100
    ordinary = bars(day_bars(rows, date="2026-10-13"))
    assert FairPricing().bar_lines(ordinary)[0]["values"][at[590]] == 1100


def test_a_spread_recorded_as_zero_uses_the_preset():
    frame = day_bars({**SWING, "09:30": (1000, 1012, 999, 1010)})
    frame["spread"] = 0.0
    b = bars(frame)
    inst = Instrument("X", contract_size=10, spread=2, leverage=1000)
    assert run(FairPricing(), b, inst, capital=100_000, use_data_spread=True).trades[0].entry_price == 1012
    b.spread[:] = 0.5
    assert run(FairPricing(), b, inst, capital=100_000, use_data_spread=True).trades[0].entry_price == 1010.5


def test_calendar():
    days = {"2026-11-26", "2026-12-25", "2026-07-03", "2026-04-03", "2026-01-01"}
    assert {iso_to_day(d) for d in days} <= exchange_holidays() and iso_to_day("2026-11-27") not in exchange_holidays()
    assert {iso_to_day(d) for d in ("2026-07-14", "2026-07-15", "2026-10-02")} <= news_days()
    assert not play({**SWING, "09:30": (1000, 1012, 999, 1010)}, date="2026-11-26").trades


def noisy(days=40, seed=4):
    rng = np.random.default_rng(seed)
    idx = pd.DatetimeIndex(np.concatenate([
        pd.date_range(f"{d.date()} 07:00", f"{d.date()} 16:30", freq="min").to_numpy() for d in pd.bdate_range("2026-10-05", periods=days)]))
    close = 27_000 + np.cumsum(rng.normal(0, 7, len(idx)))
    open_ = np.r_[27_000, close[:-1]]
    high, low = np.maximum(open_, close) + rng.exponential(3, len(idx)), np.minimum(open_, close) - rng.exponential(3, len(idx))
    return Bars.from_frame("X", "1m", pd.DataFrame({"open": open_, "high": high, "low": low, "close": close},
                                                   index=idx.tz_localize("America/New_York")))


@pytest.mark.parametrize("extra", [{}, {"sessions": "both", "bracket": "funded"}, {"signal": "structure"}])
def test_no_look_ahead(extra):
    b = noisy()
    full = run(FairPricing(extra), b, INST, capital=100_000)
    cut = len(b) // 2 + 137  # inside a session
    altered = b.slice(0, len(b))
    for name in ("open", "high", "low", "close"):
        a = getattr(b, name).copy()
        a[cut:] = a[cut:] * 0.5
        setattr(altered, name, a)
    before = lambda r: [x for x in trade_rows(r.trades) if x["exit_ts"] < b.ts[cut]]  # noqa: E731
    assert len(before(full)) > 5
    assert before(full) == before(run(FairPricing(extra), altered, INST, capital=100_000))


# ---------------------------------------------------------------- MT5 server clock
class FakeMt5:
    """Hourly index bars that pause from 17:00 to 18:00 New York, stamped by a chosen clock."""

    TIMEFRAME_H1 = 1

    def __init__(self, zone):
        self.zone = zone

    def symbols_get(self):
        return [type("S", (), {"name": "US500.k"})]

    def symbol_select(self, *_):
        return True

    def copy_rates_range(self, name, tf, start, end):
        utc = pd.date_range(start - pd.Timedelta(days=1), end + pd.Timedelta(days=1), freq="h")
        ny = utc.tz_convert("America/New_York")
        utc = utc[(ny.hour != 17) & (ny.day_of_week < 5)]
        server = utc.tz_convert("Europe/Athens").tz_localize(None) if self.zone == "eu" else (
            utc.tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7))
        stamps = server.as_unit("s").asi8
        keep = (stamps >= start.timestamp()) & (stamps <= end.timestamp())
        return np.array([(int(s),) for s in stamps[keep]], dtype=[("time", "i8")])


def test_server_clock_follows_the_broker_in_the_weeks_that_differ():
    start, end = datetime(2026, 1, 1, tzinfo=UTC), datetime(2026, 12, 31, tzinfo=UTC)
    gaps = [(str(a.date()), str(b.date())) for a, b in clock_gaps(start, end)]
    assert gaps == [("2026-03-08", "2026-03-29"), ("2026-10-25", "2026-11-01")]
    assert european_weeks(FakeMt5("us"), start, end) == []
    found = european_weeks(FakeMt5("eu"), start, end)
    assert len(found) == 2
    # 15:30 on a European server in the October week, and 16:30 the week after, are both 9:30 in New York
    stamps = np.array([pd.Timestamp("2026-10-28 15:30").timestamp(), pd.Timestamp("2026-11-04 16:30").timestamp()])
    ny = server_to_utc(stamps, found).tz_convert("America/New_York")
    assert ny.strftime("%m-%d %H:%M").tolist() == ["10-28 09:30", "11-04 09:30"]
    assert server_to_utc(stamps).tz_convert("America/New_York").strftime("%H:%M").tolist() == ["08:30", "09:30"]
