"""Paper trading: the same trades as a backtest, no look at the future, and a record that cannot change."""

from __future__ import annotations

import re
import time
from collections import namedtuple
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtester import feed as feed_module
from backtester import paper
from backtester.bars import Bars, day_to_iso
from backtester.engine import Instrument
from backtester.feed import NS, Mt5Feed, NotReady, Poll
from backtester.fills import EntryOrder
from backtester.paper import LiveEngine, PaperConfig, PaperDesk, PaperStore, Tape, compare, confirm, usual_last
from backtester.portfolio import Limits, PortfolioEngine, Sleeve
from backtester.strategies import get_strategy
from backtester.strategies.base import Strategy

MINUTE = 60 * NS


def week_bars(symbol="USTEC", seed=3, start="2024-03-18", days=12, price=18_000.0):
    """One-minute bars of whole trading days, 18:00 to 16:54 New York, with the daily pause and the weekend."""
    idx = []
    for d in pd.bdate_range(start, periods=days):
        idx.append(pd.date_range(d - pd.Timedelta(hours=6), d + pd.Timedelta(hours=16, minutes=54), freq="1min", tz="America/New_York"))
    idx = idx[0].append(idx[1:])
    rng = np.random.default_rng(seed)
    close = price * np.exp(np.cumsum(rng.standard_t(4, len(idx)) * 0.00025))
    open_ = np.r_[price, close[:-1]]
    wick = np.abs(rng.normal(0, 0.00015, (2, len(idx)))) * price
    df = pd.DataFrame({"open": open_, "high": np.maximum(open_, close) + wick[0], "low": np.minimum(open_, close) - wick[1],
                       "close": close, "volume": rng.integers(50, 500, len(idx)).astype(float), "spread": 1.5}, index=idx)
    return Bars.from_frame(symbol, "1m", df)


class FakeFeed:
    """Serves saved bars as if they were arriving, with a clock the test moves."""

    def __init__(self, bars: dict[tuple[str, str], Bars]):
        self.bars, self.now, self.broken, self.account = bars, 0, None, {"company": "Test"}

    def poll(self, wants):
        if self.broken:
            raise NotReady(self.broken)
        done, forming = {}, {}
        for k, since in wants.items():
            b = self.bars[k]
            lo, n = int(np.searchsorted(b.ts, since, "right")), int(np.searchsorted(b.ts + b.tf_ns, self.now, "right"))
            done[k] = b.slice(lo, max(lo, n))
            part = b.slice(n, n + 1) if n < len(b) and b.ts[n] <= self.now else None
            if part is not None:  # only the open is known when a bar starts
                f = (self.now - b.ts[n]) / b.tf_ns
                o, c = part.open[0], part.close[0]
                mid = o + (c - o) * f
                part = Bars(b.symbol, b.timeframe, part.ts, part.open, np.maximum(part.open, mid) + (part.high - np.maximum(o, c)) * f,
                            np.minimum(part.open, mid) - (np.minimum(o, c) - part.low) * f, np.array([mid]), part.volume, part.spread,
                            part.day, part.minute)
            forming[k] = part
        return Poll(self.now, done, forming, {})

    def ticks(self, symbol, start, end):
        b = self.bars[symbol, "1m"]
        lo, hi = np.searchsorted(b.ts, (start, end))
        if hi <= lo:
            return None
        s = slice(int(lo), int(hi))
        ts = (b.ts[s][:, None] + np.array([0, 15, 30, 59]) * NS).ravel()
        bid = np.c_[b.open[s], b.low[s], b.high[s], b.close[s]].ravel()
        return ts, bid, bid + 2.0


def report_of(slug, markets, tf, params=None, trades=()):
    s = get_strategy(slug)
    return {"id": "20240101-000000-abcd", "name": f"{s.name} test", "trades": list(trades), "summary": {"win_rate_pct": 40.0},
            "config": {"strategy": slug, "params": params or {}, "source": "mt5", "timeframe": tf, "markets": markets, "start": "2023-01-02",
                       "end": "2023-12-29", "broker": "quanttekel"},
            "instruments": {m: vars(Instrument(m, tick_size=0.01, slippage=0.5, commission_per_lot_side=0.1, leverage=100)) for m in markets}}


@pytest.fixture
def desk(tmp_path, monkeypatch):
    def build(bars, now, report, limits=None, **cfg):
        f = FakeFeed(bars)
        f.now = now
        monkeypatch.setattr(paper.time, "time_ns", lambda: f.now)
        d = PaperDesk(PaperStore(tmp_path), f)
        sid = d.open(PaperConfig(run_id="x", **cfg), [(report, 1.0)], limits or Limits(), "test")
        return d, f, sid

    return build


def advance(d, f, sid, until, step):
    while f.now < until:
        f.now = min(until, f.now + step)
        row = d.store.session(sid)
        if row["status"] != "running":
            return
        d.step(row)


def legs_of(engine):
    return [(x["trade_id"], x["ts"], x["kind"], x["side"], x["lots"], round(x["price"], 6), x["reason"]) for x in engine.legs]


# ---------------------------------------------------------------- the same trades as a backtest
@pytest.mark.parametrize("slug", ["krista-levels", "percoco-open"])
def test_minute_by_minute_gives_the_backtest_trades(desk, slug):
    b = week_bars(days=9)
    first = int(b.ts[np.searchsorted(b.day, np.unique(b.day)[6])])  # the start of the seventh trading day
    report = report_of(slug, ["USTEC"], "1m")
    d, f, sid = desk({("USTEC", "1m"): b}, first, report)
    advance(d, f, sid, int(b.ts[-1]) + 2 * MINUTE, 17 * MINUTE)
    live = d.live[sid]
    inst = {"USTEC": Instrument(**report["instruments"]["USTEC"])}
    cfg = live.runs[0]
    days = dict(start_day=int(b.day[np.searchsorted(b.ts, first)]), end_day=int(b.day[-1]))
    e = PortfolioEngine([Sleeve("x", cfg, 1.0, {"USTEC": b}, inst, {}, True)], capital=100_000, **days)
    e.run()
    test = [x for x in legs_of(e) if x[-1] != "end_of_test"]
    assert len(test) >= 2 and legs_of(live.engine)[:len(test)] == test
    assert len(live.booked) == len(live.engine.legs) and all(x["quote"] for x in live.booked)


def test_a_restart_and_a_long_absence_change_nothing(desk, tmp_path):
    b = week_bars(seed=5, days=9)
    first, end = int(b.ts[np.searchsorted(b.day, np.unique(b.day)[5])]), int(b.ts[-1]) + 2 * MINUTE
    d, f, sid = desk({("USTEC", "1m"): b}, first, report_of("krista-levels", ["USTEC"], "1m"))
    advance(d, f, sid, first + 1390 * MINUTE, 3 * MINUTE)
    before = len(d.live[sid].booked)
    again = PaperDesk(PaperStore(tmp_path), f)  # the app is started again two days later
    f.now = end
    again.step(again.store.session(sid))
    whole = legs_of(again.live[sid].engine)
    advance(d, f, sid, end, end)
    d.step(d.store.session(sid))
    assert legs_of(d.live[sid].engine) == whole and len(whole) > before > 0
    late = again.live[sid].booked[before:]
    assert late and all(x["seen"] - x["at"] > paper.LIVE_WITHIN for x in late[:-1])
    assert any(t["late"] for t in again.views[sid]["trades"]) and not again.views[sid]["trades"][0]["late"]


# ---------------------------------------------------------------- a strategy that does as it is told
class Script(Strategy):
    params, timeframes, default_timeframe, name = (), ("1m", "15m", "1d"), "1m", "Script"
    plan: dict = {}

    def on_bar_open(self, ctx, symbol):
        b, n = ctx.bars(symbol)
        for what in self.plan.get(int(b.ts[n]), ()):
            if what == "close":
                ctx.close(symbol, "timed")
            elif what == "close at end":
                ctx.close_at_end(symbol, "session_end")
            else:
                ctx.enter(EntryOrder(symbol, **what))


@pytest.fixture
def script(monkeypatch):
    def use(plan):
        Script.plan = plan
        monkeypatch.setattr(paper, "get_strategy", lambda slug: Script)
        monkeypatch.setattr(paper, "RunConfig", lambda **kw: SimpleNamespace(
            **{"params": {}, **{k: v for k, v in kw.items() if k != "params"}}, model_dump=lambda mode: kw))
        monkeypatch.setattr("backtester.portfolio.get_strategy", lambda slug: lambda params, tf: Script())
        report = report_of("revelio-turtle", ["US500"], "1m")
        report["config"]["strategy"] = "script"
        report["instruments"]["US500"] = vars(Instrument("US500", leverage=1000))
        return report

    return use


def flat(rows, start="2024-03-20 10:00", tf="1m", symbol="US500"):
    idx = pd.date_range(start, periods=len(rows), freq={"1m": "1min", "15m": "15min"}[tf], tz="America/New_York")
    return Bars.from_frame(symbol, tf, pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx, dtype=float))


QUIET = (100, 101, 99, 100)
BUY = {"side": 1, "kind": "market", "lots": 2, "stop_level": 90.0}


def test_orders_from_before_the_start_do_not_exist(desk, script):
    b = flat([QUIET] * 12)
    report = script({int(b.ts[2]): [BUY], int(b.ts[6]): [BUY]})
    d, f, sid = desk({("US500", "1m"): b}, int(b.ts[4]) + 20 * NS, report)
    advance(d, f, sid, int(b.ts[9]), 20 * NS)
    assert [x["ts"] for x in d.live[sid].engine.legs] == [int(b.ts[6])]


def test_the_bar_in_progress_is_shown_but_not_recorded(desk, script):
    b = flat([QUIET] * 5 + [(100, 120, 100, 120)] + [(120, 121, 119, 120)] * 4)
    report = script({int(b.ts[5]): [BUY]})
    d, f, sid = desk({("US500", "1m"): b}, int(b.ts[4]) + 1, report)
    advance(d, f, sid, int(b.ts[5]) + 30 * NS, 10 * NS)
    v, live = d.views[sid], d.live[sid]
    assert v["positions"][0]["entry_price"] == 100 and v["positions"][0]["open_result"] == pytest.approx(20)
    assert v["equity"] == pytest.approx(100_020) and live.engine.legs == [] and live.booked == []
    advance(d, f, sid, int(b.ts[6]) + 1, 10 * NS)
    assert len(live.engine.legs) == 1 and live.booked == []  # complete, but other markets may still report
    advance(d, f, sid, int(b.ts[7]) + 5 * NS, 10 * NS)
    assert len(live.booked) == 1 and not d.views[sid]["trades"][0]["late"]


def test_stop_closes_at_the_last_price_even_without_mt5(desk, script):
    b = flat([QUIET] * 5 + [(100, 110, 100, 110)] * 1 + [(110, 111, 109, 110)] * 4)
    report = script({int(b.ts[5]): [BUY], int(b.ts[8]): ["close"]})
    d, f, sid = desk({("US500", "1m"): b}, int(b.ts[4]) + 1, report)
    advance(d, f, sid, int(b.ts[7]), 10 * NS)
    d.stop(sid)
    f.broken = "closed"
    again = PaperDesk(d.store, f)  # not even the process that recorded it is left
    again.step(d.store.session(sid))
    row, v = d.store.session(sid), d.store.view(sid)
    assert row["status"] == "stopped" and v["positions"] == [] and v["equity"] == pytest.approx(100_020)
    assert v["trades"][0]["exit_reason"] == "end_of_test" and len(d.store.legs(sid)) == 2


def test_a_close_at_the_open_is_kept_when_mt5_goes_away(desk, script):
    b = Bars.from_frame("US500", "15m", pd.DataFrame([QUIET] * 8, columns=["open", "high", "low", "close"], dtype=float, index=pd.date_range(
        "2024-03-20 10:00", periods=8, freq="15min", tz="America/New_York")))
    fine = flat([QUIET] * 120)
    report = script({int(b.ts[3]): [BUY], int(b.ts[5]): ["close"]})
    report["config"]["timeframe"] = "15m"
    d, f, sid = desk({("US500", "15m"): b, ("US500", "1m"): fine}, int(b.ts[2]) + 1, report)
    advance(d, f, sid, int(b.ts[5]) + 5 * MINUTE, 30 * NS)
    assert [x["reason"] for x in d.live[sid].booked] == ["entry", "timed"]  # booked while its bar is still in progress
    d.stop(sid)
    f.broken = "closed"
    PaperDesk(d.store, f).step(d.store.session(sid))
    assert d.store.session(sid)["status"] == "stopped" and len(d.store.legs(sid)) == 2


def test_a_changed_strategy_ends_the_session_and_keeps_the_record(desk, script):
    b = flat([QUIET] * 12)
    report = script({int(b.ts[5]): [BUY]})
    d, f, sid = desk({("US500", "1m"): b}, int(b.ts[4]) + 1, report)
    advance(d, f, sid, int(b.ts[8]), 20 * NS)
    Script.plan = {int(b.ts[6]): [BUY]}
    advance(d, f, sid, int(b.ts[9]) + 1, 20 * NS)
    assert d.store.session(sid)["status"] == "ended" and "changed" in d.store.view(sid)["ended"]
    assert [x["ts"] for x in d.store.legs(sid)] == [int(b.ts[5])] and len(d.store.view(sid)["trades"]) == 1


def test_waiting_for_mt5_keeps_the_last_picture(desk, script):
    b = flat([QUIET] * 12)
    d, f, sid = desk({("US500", "1m"): b}, int(b.ts[4]) + 1, script({}))
    advance(d, f, sid, int(b.ts[6]), 20 * NS)
    f.broken = "MetaTrader 5 is closed."
    d.step(d.store.session(sid))
    shown = d.show(sid)
    assert shown["message"] == "MetaTrader 5 is closed." and shown["status"] == "running" and shown["view"]["equity"] == 100_000


# ---------------------------------------------------------------- no look at the future
def test_usual_last_bar_uses_earlier_days_only():
    b = week_bars(days=15)
    last = usual_last(b)
    ends = np.flatnonzero(np.r_[np.diff(b.day) != 0, True])
    assert last[ends[1:]].all() and last.sum() == len(ends) - 1  # nothing is known on the first day
    early = ends[9] - 200  # the market closes early on the tenth day
    keep = np.r_[0:early, ends[9] + 1:len(b)]
    short = Bars("USTEC", "1m", **{k: getattr(b, k)[keep] for k in paper.FIELDS})
    marked = usual_last(short)
    assert not marked[early - 1] and marked.sum() == len(ends) - 2
    for cut in (ends[4] + 1, ends[11] - 50):
        assert (usual_last(b.slice(0, int(cut))) == last[:cut]).all()


def test_live_engine_asks_the_schedule_and_not_the_next_bar(script, monkeypatch):
    script({})
    b = week_bars("US500", days=8)
    cfg = SimpleNamespace(strategy="script", params={}, timeframe="1m")
    sleeve = Sleeve("x", cfg, 1.0, {"US500": b}, {"US500": Instrument("US500")}, {})
    e = LiveEngine([sleeve], opened=int(b.ts[0]), complete={"0:US500": len(b)}, capital=1000, start_day=int(b.day[0]))
    ctx, m = e.strategy.contexts[0], e.markets["0:US500"]
    m.i = len(b) - 1  # the newest bar: a backtest could not know that the day is over
    assert ctx.is_last_bar_of_day("US500")
    m.i -= 1
    assert not ctx.is_last_bar_of_day("US500")


def test_a_saved_bar_never_changes(tmp_path):
    store, b = PaperStore(tmp_path), flat([QUIET] * 5)
    store.add_bars("s", [b], [])
    other = flat([(100, 150, 50, 140)] * 6)
    store.add_bars("s", [other], [])
    t = store.tape("s", "US500", "1m")
    assert t.n == 6 and t.data["high"][:6].tolist() == [101] * 5 + [150]
    tape = Tape("US500", "1m")
    tape.add(b)
    assert len(tape.add(other)) == 1 and tape.data["high"][4] == 101


# ---------------------------------------------------------------- checks against real quotes
def leg(side, chart, closing=False, span=(0, 100)):
    return {"side": side, "chart": chart, "closing": closing, "span": list(span)}


def test_confirm_finds_the_first_possible_quote():
    ts, bid = np.array([0, 10, 20, 30, 40]), np.array([100.0, 98.0, 103.0, 97.0, 99.0])
    ticks = ts, bid, bid + 0.5
    assert confirm(leg("buy", 100.0), ticks) == {"ts": 0, "price": 100.5, "spread": 0.5}  # at the open
    assert confirm(leg("buy", 102.0), ticks)["price"] == 103.5  # a breakout fills where the price jumped to
    assert confirm(leg("sell", 99.0), ticks)["price"] == 98.0
    assert confirm(leg("sell", 99.0), ticks, after=20)["price"] == 97.0  # the exit comes after the entry
    assert confirm(leg("sell", 99.0, closing=True, span=(0, 41)), ticks)["ts"] == 40
    assert confirm(leg("buy", 110.0), ticks) is None and confirm(leg("buy", 1.0), None) is None


def test_slip_is_positive_when_the_real_quote_was_worse(desk, script):
    b = flat([QUIET] * 12)
    d, f, sid = desk({("US500", "1m"): b}, int(b.ts[3]) + 1, script({int(b.ts[5]): [BUY], int(b.ts[7]): ["close"]}))
    advance(d, f, sid, int(b.ts[10]), 20 * NS)
    t = d.views[sid]["trades"][0]
    assert t["closed"] and t["slip"] == pytest.approx(4)  # bought 2 lots at a quote 2.0 higher, sold at the same price
    assert d.views[sid]["ticks"] == {"trades": 1, "average": pytest.approx(4)}


def test_compare_with_the_backtest():
    ref = {"trades": 200, "per_week": 4, "unit": "R", "win_rate_pct": 50, "values": [-1.0, 1.5] * 100}
    made = lambda r: [{"net": x, "risk": 1.0, "equity_at_entry": 1000} for x in r]  # noqa: E731
    assert compare(ref, made([1.5, -1, 1.5]), 1)["verdict"] is None
    assert compare(ref, made([1.5, -1] * 5), 1)["verdict"] == "inside"
    assert compare(ref, made([-1] * 20), 1)["verdict"] == "below"
    assert compare(ref, made([2] * 20), 1)["verdict"] == "above"


# ---------------------------------------------------------------- the MT5 side
Tick = namedtuple("Tick", "time time_msc bid ask")


class FakeMt5:
    TIMEFRAME_M1, TIMEFRAME_M5, TIMEFRAME_M15, TIMEFRAME_M30, TIMEFRAME_H1, TIMEFRAME_H4, TIMEFRAME_D1 = 1, 5, 15, 30, 60, 240, 1440
    COPY_TICKS_INFO = 1

    def __init__(self, server_now, quote_age=1.0, bars_behind=0):
        self.server_now, self.quote_age, self.behind, self.connected = server_now, quote_age, bars_behind, True

    def terminal_info(self):
        return SimpleNamespace(connected=self.connected)

    def account_info(self):
        return SimpleNamespace(company="Test", server="Test-Server")

    def symbols_get(self):
        return [SimpleNamespace(name=n) for n in ("US500.k", "BTCUSD.k")]

    def symbol_select(self, *_):
        return True

    def symbol_info(self, _):
        return SimpleNamespace(point=0.01)

    def symbol_info_tick(self, _):
        t = self.server_now - self.quote_age
        return Tick(int(t), int(t * 1000), 100.0, 100.2)

    def copy_rates_range(self, _, minutes, start, end):
        step = minutes * 60
        newest = int((self.server_now - self.quote_age) // step * step) - self.behind * step
        t = np.arange(max(int(start.timestamp()) // step * step, newest - 50 * step), min(int(end.timestamp()), newest) + 1, step)
        out = np.zeros(len(t), [("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"), ("close", "f8"), ("tick_volume", "u8"), ("spread", "i4")])
        out["time"], out["spread"], out["tick_volume"] = t, 20, 5
        for k in ("open", "high", "low", "close"):
            out[k] = 100
        return out


@pytest.fixture
def mt5(monkeypatch):
    def build(utc, server_hours, **kw):
        now = pd.Timestamp(utc, tz="UTC").timestamp()
        fake = FakeMt5(now + server_hours * 3600, **kw)
        monkeypatch.setattr(feed_module, "terminal_running", lambda: True)
        monkeypatch.setattr(feed_module.data, "mt5_connect", lambda: fake)
        monkeypatch.setattr(feed_module.time, "time", lambda: now)
        since = int((now - 1800) * NS)
        return Mt5Feed(), fake, {("US500", "1m"): since, ("US500", "1d"): since - 5 * 86_400 * NS}

    return build


def utc(ns):
    return str(pd.Timestamp(int(ns), unit="ns", tz="UTC"))[:16]


def test_only_ended_bars_count_and_the_daily_bar_follows_the_server(mt5):
    f, _, wants = mt5("2024-07-10 20:59:30", 3)  # 23:59:30 at the broker
    p = f.poll(wants)
    assert utc(p.done["US500", "1m"].ts[-1]) == "2024-07-10 20:58" and utc(p.forming["US500", "1m"].ts[0]) == "2024-07-10 20:59"
    assert day_to_iso(p.done["US500", "1d"].day[-1]) == "2024-07-09" and day_to_iso(p.forming["US500", "1d"].day[0]) == "2024-07-10"
    assert p.done["US500", "1m"].spread[-1] == pytest.approx(0.2) and p.quotes["US500"]["fresh"]


def test_a_bar_waits_two_seconds_after_its_end(mt5):
    f, _, wants = mt5("2024-07-10 15:00:01", 3, quote_age=0.1)
    assert utc(f.poll(wants).done["US500", "1m"].ts[-1]) == "2024-07-10 14:58"


def test_a_quiet_feed_holds_bars_back(mt5):
    f, _, wants = mt5("2024-07-10 15:02:30", 3, quote_age=140)
    p = f.poll(wants)
    assert utc(p.done["US500", "1m"].ts[-1]) < "2024-07-10 14:58" and not p.quotes["US500"]["fresh"]


def test_old_bars_next_to_a_fresh_quote_are_refused(mt5):
    f, _, wants = mt5("2024-07-10 15:00:30", 3, bars_behind=10)
    with pytest.raises(NotReady, match="still loading"):
        f.poll(wants)


def test_lost_connection_and_strange_clock_are_refused(mt5):
    f, fake, wants = mt5("2024-07-10 15:00:30", 3)
    fake.connected = False
    with pytest.raises(NotReady, match="lost its connection"):
        f.poll(wants)
    f, _, wants = mt5("2024-07-10 15:00:30", 5)
    with pytest.raises(NotReady, match="clock"):
        f.poll(wants)


def test_weeks_between_the_clock_changes_follow_the_servers_clock(mt5):
    for hours in (3, 2):  # New York changed on March 10, 2024; Europe changes on March 31
        f, _, wants = mt5("2024-03-20 15:00:30", hours)
        assert utc(f.poll(wants).forming["US500", "1m"].ts[0]) == "2024-03-20 15:00"


def test_a_wrong_computer_clock_is_corrected(mt5, monkeypatch):
    f, fake, wants = mt5("2024-07-10 15:00:30", 3)
    monkeypatch.setattr(feed_module.time, "time", lambda: fake.server_now - 3 * 3600 + 50)  # 50 seconds ahead
    assert utc(f.poll(wants).forming["US500", "1m"].ts[0]) == "2024-07-10 15:00"


def test_nothing_in_the_engine_can_place_an_order():
    for p in Path(paper.__file__).parent.rglob("*.py"):
        assert not re.search(r"order_send|order_check|TRADE_ACTION", p.read_text("utf-8")), p.name


def test_one_process_runs_the_sessions(tmp_path):
    s = PaperStore(tmp_path)
    assert s.lease(1, 100) and not s.lease(2, 110) and s.lease(1, 120) and s.lease(2, 151) and not s.lease(1, 152)
    s.release(2)
    assert s.lease(1, 153)


def test_api_lists_and_refuses(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient

    from backtester import api
    monkeypatch.setattr(api, "paper_desk", PaperDesk(PaperStore(tmp_path), FakeFeed({})))
    c = TestClient(api.app)
    assert c.get("/api/paper").json() == []
    assert c.get("/api/paper/20240101-000000-abcd").status_code == 404
    assert c.post("/api/paper", json={}).status_code == 422
    assert c.post("/api/paper", json={"run_id": "20000101-000000-abcd"}).status_code == 404
    with TestClient(api.app):  # starting and stopping the app starts and stops the thread
        time.sleep(0.05)
        assert api.paper_desk.thread.is_alive()
    assert not api.paper_desk.thread.is_alive()
