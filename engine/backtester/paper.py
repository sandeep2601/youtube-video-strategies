"""Paper trading: saved reports continued on live MT5 prices with the same strategy code and the same engine.

No order is ever sent anywhere. Whenever a bar completes, the session's bars are replayed from its start through the
portfolio engine, so a paper trade and a backtest trade come from the same code, and a closed app or a sleeping computer
catches up by itself. Three rules keep the record honest:
  - a completed bar is saved once and never changed afterwards;
  - a finished fill is saved too, and every later replay has to reproduce it, otherwise the session stops;
  - the day's last bar is recognised from the market's usual hours on earlier days, never from the bar that follows.
The bar in progress is worked out on a copy of the engine, for display only.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import os
import secrets
import sqlite3
import threading
import time
from collections import Counter
from collections.abc import Callable
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, model_validator

from . import DATA_ROOT, analytics, presets
from .bars import NY, TF_MINUTES, Bars, day_to_iso
from .data import MARKETS, DataError
from .engine import Instrument, Market
from .feed import NS, Mt5Feed, NotReady, Poll
from .portfolio import Limits, PortfolioEngine, Sleeve, bar_times
from .runs import RUN_ID, RunNotFound, jsonable
from .service import FINER, PropRules, RunConfig, instruments
from .strategies import get_strategy

log = logging.getLogger("backtester")
DAY = 86_400 * NS
NEVER = 10**6  # a trading day far in the future
HISTORY = 45  # calendar days of intraday bars, enough to learn each weekday's usual close
BOOK_AFTER = 60 * NS  # a fill is final once every market had time to report the same minute
LIVE_WITHIN = 240 * NS  # fills noticed later than this were worked out afterwards
FIELDS = ("ts", "open", "high", "low", "close", "volume", "spread", "day", "minute")


# -------------------------------------------------------------------- settings
class PaperConfig(BaseModel):
    """One saved report, or one saved portfolio with its shares and limits."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field("", max_length=120)
    run_id: str | None = None
    portfolio_id: str | None = None
    capital: float = Field(100_000, gt=0, le=1e9)
    broker: str | None = None  # None keeps the costs of every report
    prop_firm: str | None = None
    prop_rules: PropRules | None = None

    @model_validator(mode="after")
    def _check(self) -> PaperConfig:
        if (self.run_id is None) == (self.portfolio_id is None):
            raise ValueError("Choose one saved report or one saved portfolio.")
        if self.broker:
            presets.broker(self.broker)
        if self.prop_firm and self.prop_rules is None:
            self.prop_rules = PropRules(**presets.prop_firm(self.prop_firm)["rules"])
        return self


# -------------------------------------------------------------------- bars that grow
class Tape:
    """One market's bars in arrays with spare room. The slot after the last complete bar holds the one in progress."""

    def __init__(self, symbol: str, tf: str):
        self.symbol, self.tf, self.n, self.forming = symbol, tf, 0, False
        self.data = {k: np.zeros(4096, np.int64 if k in ("ts", "day", "minute") else float) for k in FIELDS}

    @property
    def last(self) -> int | None:
        return int(self.data["ts"][self.n - 1]) if self.n else None

    def add(self, b: Bars) -> Bars:
        """Append bars newer than the last one and return them. Anything older is ignored, because it is settled."""
        if self.n:
            b = b.slice(int(np.searchsorted(b.ts, self.last, "right")), len(b))
        need = self.n + len(b) + 1
        for k, old in self.data.items():
            if need > len(old):
                old = self.data[k] = np.concatenate([old, np.zeros(need, old.dtype)])
            old[self.n:self.n + len(b)] = getattr(b, k)
        self.n += len(b)
        if len(b):
            self.forming = False
        return b

    def shape(self, b: Bars | None) -> bool:
        """Set the bar in progress. True when it is a bar that had not started before."""
        if b is None or not len(b) or (self.n and b.ts[0] <= self.last):
            self.forming = False
            return False
        new = not self.forming or self.data["ts"][self.n] != b.ts[0]
        for k, v in self.data.items():
            # the opening price of a started bar is settled
            if new or k != "open":
                v[self.n] = getattr(b, k)[0]
        self.forming = True
        return new

    def bars(self) -> Bars:
        cut = slice(0, self.n + self.forming)
        return Bars(self.symbol, self.tf, **{k: v[cut] for k, v in self.data.items()})


def usual_last(b: Bars) -> np.ndarray:
    """Whether each bar is at or after the minute at which that weekday's trading usually ends, judged from the six
    previous days of the same weekday. Uses earlier days only."""
    if b.timeframe == "1d" or not len(b):
        return np.ones(len(b), dtype=bool)
    since = (b.minute - 17 * 60) % 1440  # minutes into the trading day
    edges = np.flatnonzero(np.diff(b.day) != 0)
    starts, ends = np.r_[0, edges + 1], np.r_[edges, len(b) - 1]
    days, finals = b.day[ends], since[ends]
    out = np.zeros(len(b), dtype=bool)
    for k in range(1, len(days)):
        same = np.flatnonzero((days[:k] - days[k]) % 7 == 0)
        known = finals[same[-6:]] if len(same) else finals[max(0, k - 6):k]
        counts = Counter(known.tolist())
        usual = max(counts, key=lambda m: (counts[m], m))
        out[starts[k]:ends[k] + 1] = since[starts[k]:ends[k] + 1] >= usual
    return out


# -------------------------------------------------------------------- engine
class LiveEngine(PortfolioEngine):
    """The portfolio engine on bars that are still arriving: nothing is closed at the end of the data."""

    def __init__(self, sleeves: list[Sleeve], *, opened: int, complete: dict[str, int], **kw: Any):
        super().__init__(sleeves, end_day=NEVER, **kw)
        self.opened, self.complete = opened, complete
        self.curve: list[tuple[int, float]] = [(opened, self.capital)]
        self.spans: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        for key, m in self.markets.items():
            m.last = usual_last(m.bars)
            self.spans[key] = bar_times(m.bars, m.first)

    def stopped(self, m: Market) -> bool:
        # orders from before the session started do not exist
        return self.now < self.opened or super().stopped(m)

    def play(self) -> None:
        self._play(self.complete)

    def peek(self, now: int) -> LiveEngine:
        """A copy in which the bars in progress have been traded up to this moment."""
        shared: dict[int, Any] = {}
        for m in self.markets.values():
            for b in (m.bars, m.detail):
                if b is not None:
                    shared[id(b)] = b
                    shared.update((id(v), v) for v in vars(b).values() if isinstance(v, np.ndarray))
        for pair in self.spans.values():
            shared.update((id(v), v) for v in pair)
        e = copy.deepcopy(self, shared)
        e.now = now
        active = [k for k in sorted(e.markets) if e.markets[k].i >= e.complete[k]]
        for k in active:
            e.markets[k].end_request = None  # its moment has not come
            e._replay(k)
        if active:
            e._mark(active)
        return e

    def _mark(self, active: list[str]) -> None:
        super()._mark(active)
        if self.now >= self.opened and self.equity_now != self.curve[-1][1]:
            self.curve.append((self.now, self.equity_now))

    def _commit(self, m: Market, keep_open: bool = False) -> None:
        fills, n = list(m.state.fills), len(self.legs)
        super()._commit(m, keep_open)
        key = f"{m.owner}:{m.symbol}"
        start, end = (int(x[m.i - m.first]) for x in self.spans[key])
        for leg, f in zip(self.legs[n:], fills, strict=True):
            at_end = f.ts == int(m.bars.ts[m.i]) + m.bars.tf_ns
            lo, hi = (f.ts, f.ts + m.detail.tf_ns) if f.detail and m.detail is not None else (start, end)
            # `at` is when the engine learned of it; `span` is where the broker's quotes can confirm it
            leg.update(symbol=m.symbol, sleeve=m.owner, at=self.now, chart=f.chart_price, closing=at_end, span=[lo, hi])


def confirm(leg: dict[str, Any], ticks: tuple[np.ndarray, np.ndarray, np.ndarray] | None, after: int = 0) -> dict[str, Any] | None:
    """The first real quote at which this fill could have happened. `after` is the time of the trade's earlier fill."""
    if ticks is None:
        return None
    ts, bid, ask = ticks
    if leg["closing"]:
        i = int(np.searchsorted(ts, leg["span"][1])) - 1
    else:
        lo = int(np.searchsorted(ts, after))
        if lo >= len(ts):
            return None
        eps = abs(leg["chart"]) * 1e-7
        reached = bid[lo:] >= leg["chart"] - eps if bid[lo] <= leg["chart"] else bid[lo:] <= leg["chart"] + eps
        if not reached.any():
            return None
        i = lo + int(reached.argmax())
    if i < 0:
        return None
    return {"ts": int(ts[i]), "price": float(ask[i] if leg["side"] == "buy" else bid[i]), "spread": float(ask[i] - bid[i])}


# -------------------------------------------------------------------- comparison with the backtest
def _measure(trades: list[dict[str, Any]], share: float = 1.0) -> tuple[str, list[float]]:
    """Results in R, or in % of the strategy's money when its trades have no stop."""
    r = [t["net"] / t["risk"] for t in trades if t["risk"] > 0]
    if trades and len(r) >= 0.9 * len(trades):
        return "R", r
    return "%", [100 * t["net"] / (t["equity_at_entry"] * share) for t in trades if t["equity_at_entry"] > 0]


def reference(report: dict[str, Any]) -> dict[str, Any]:
    c, trades = report["config"], report["trades"]
    unit, values = _measure(trades)
    weeks = max(1.0, (datetime.fromisoformat(c["end"]) - datetime.fromisoformat(c["start"])).days / 7)
    return {"trades": len(trades), "per_week": len(trades) / weeks, "unit": unit, "values": [round(v, 4) for v in values],
            "win_rate_pct": report["summary"].get("win_rate_pct"), "source": c["source"], "timeframe": c["timeframe"],
            "broker_name": presets.broker(c["broker"])["name"]}


def compare(ref: dict[str, Any], closed: list[dict[str, Any]], share: float) -> dict[str, Any]:
    """Is the average trade inside the range that luck alone gives the backtest's own trades?"""
    out = {k: ref[k] for k in ("trades", "per_week", "unit", "win_rate_pct")}
    out["average"] = float(np.mean(ref["values"])) if ref["values"] else None
    _, own = _measure(closed, share) if ref["unit"] == "%" else ("R", [t["net"] / t["risk"] for t in closed if t["risk"] > 0])
    out.update(own=float(np.mean(own)) if own else None, low=None, high=None, verdict=None)
    if len(own) >= 5 and len(ref["values"]) >= 20:
        luck = np.random.default_rng(7).choice(ref["values"], (4000, len(own))).mean(axis=1)
        out["low"], out["high"] = (float(x) for x in np.percentile(luck, (5, 95)))
        out["verdict"] = "below" if out["own"] < out["low"] else "above" if out["own"] > out["high"] else "inside"
    return out


# -------------------------------------------------------------------- storage
class PaperStore:
    def __init__(self, root: Path | None = None):
        folder = Path(root or DATA_ROOT) / "paper"
        folder.mkdir(parents=True, exist_ok=True)
        self.db = folder / "paper.sqlite"
        with closing(self._conn()) as c, c:
            c.execute("PRAGMA journal_mode = WAL")
            c.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, created TEXT NOT NULL, name TEXT NOT NULL, "
                      "status TEXT NOT NULL, opened INTEGER NOT NULL, config TEXT NOT NULL, view TEXT)")
            c.execute("CREATE TABLE IF NOT EXISTS bars (session TEXT, symbol TEXT, tf TEXT, ts INTEGER, open REAL, high REAL, "
                      "low REAL, close REAL, volume REAL, spread REAL, day INTEGER, minute INTEGER, "
                      "PRIMARY KEY (session, symbol, tf, ts)) WITHOUT ROWID")
            c.execute("CREATE TABLE IF NOT EXISTS started (session TEXT, symbol TEXT, tf TEXT, bar TEXT NOT NULL, "
                      "PRIMARY KEY (session, symbol, tf)) WITHOUT ROWID")
            c.execute("CREATE TABLE IF NOT EXISTS legs (session TEXT, n INTEGER, leg TEXT NOT NULL, seen INTEGER NOT NULL, quote TEXT, "
                      "PRIMARY KEY (session, n)) WITHOUT ROWID")
            c.execute("CREATE TABLE IF NOT EXISTS worker (one INTEGER PRIMARY KEY CHECK (one = 1), pid INTEGER, at REAL)")

    def _conn(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db, timeout=20)

    def create(self, name: str, opened: int, config: dict[str, Any], bars: list[Bars]) -> str:
        now = datetime.now(UTC)
        new = f"{now:%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"
        with closing(self._conn()) as c, c:
            for b in bars:
                self._put(c, new, b)
            c.execute("INSERT INTO sessions VALUES (?,?,?,?,?,?,NULL)",
                      (new, now.isoformat(timespec="seconds"), name[:120], "running", opened, json.dumps(jsonable(config))))
        return new

    @staticmethod
    def _put(c: sqlite3.Connection, session: str, b: Bars) -> None:
        cols = [getattr(b, k).tolist() for k in FIELDS]
        # a bar that is already there stays as it was first seen
        c.executemany(f"INSERT OR IGNORE INTO bars (session, symbol, tf, {', '.join(FIELDS)}) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                      [(session, b.symbol, b.timeframe, *row) for row in zip(*cols, strict=True)])

    def add_bars(self, session: str, bars: list[Bars], started: list[Bars]) -> None:
        """Complete bars, and bars that have just started: their opening price already counts."""
        with closing(self._conn()) as c, c:
            for b in bars:
                self._put(c, session, b)
            for b in started:
                c.execute("INSERT OR REPLACE INTO started VALUES (?,?,?,?)",
                          (session, b.symbol, b.timeframe, json.dumps(jsonable({k: getattr(b, k)[0] for k in FIELDS}))))

    def tape(self, session: str, symbol: str, tf: str) -> Tape:
        with closing(self._conn()) as c:
            rows = c.execute(f"SELECT {', '.join(FIELDS)} FROM bars WHERE session = ? AND symbol = ? AND tf = ? ORDER BY ts",
                             (session, symbol, tf)).fetchall()
            begun = c.execute("SELECT bar FROM started WHERE session = ? AND symbol = ? AND tf = ?", (session, symbol, tf)).fetchone()
        t = Tape(symbol, tf)
        if rows:
            cols = list(zip(*rows, strict=True))
            t.add(Bars(symbol, tf, **{k: np.array([math.nan if x is None else x for x in v], t.data[k].dtype)
                                      for k, v in zip(FIELDS, cols, strict=True)}))
        if begun:
            t.shape(Bars(symbol, tf, **{k: np.array([math.nan if v is None else v], t.data[k].dtype) for k, v in json.loads(begun[0]).items()}))
        return t

    def sessions(self, status: str | None = None) -> list[dict[str, Any]]:
        with closing(self._conn()) as c:
            rows = c.execute("SELECT id, created, name, status, opened, config FROM sessions ORDER BY id DESC").fetchall()
        keys = ("id", "created", "name", "status", "opened", "config")
        out = [dict(zip(keys, r, strict=True)) for r in rows if status is None or r[3] == status]
        return [{**r, "config": json.loads(r["config"])} for r in out]

    def session(self, session: str) -> dict[str, Any]:
        found = next((s for s in self.sessions() if s["id"] == session), None) if RUN_ID.match(session) else None
        if found is None:
            raise RunNotFound(session)
        return found

    def legs(self, session: str) -> list[dict[str, Any]]:
        with closing(self._conn()) as c:
            rows = c.execute("SELECT leg, seen, quote FROM legs WHERE session = ? ORDER BY n", (session,)).fetchall()
        return [{**json.loads(leg), "seen": seen, "quote": json.loads(quote) if quote else None} for leg, seen, quote in rows]

    def book(self, session: str, n: int, leg: dict[str, Any], seen: int, quote: dict[str, Any] | None) -> None:
        with closing(self._conn()) as c, c:
            c.execute("INSERT OR IGNORE INTO legs VALUES (?,?,?,?,?)",
                      (session, n, json.dumps(jsonable(leg)), seen, json.dumps(quote) if quote else None))

    def set(self, session: str, **values: Any) -> None:
        with closing(self._conn()) as c, c:
            for k, v in values.items():
                c.execute(f"UPDATE sessions SET {k} = ? WHERE id = ?", (v, session))

    def view(self, session: str) -> dict[str, Any] | None:
        with closing(self._conn()) as c:
            row = c.execute("SELECT view FROM sessions WHERE id = ?", (session,)).fetchone()
        return json.loads(row[0]) if row and row[0] else None

    def delete(self, session: str) -> None:
        with closing(self._conn()) as c, c:
            for table, key in (("bars", "session"), ("started", "session"), ("legs", "session"), ("sessions", "id")):
                c.execute(f"DELETE FROM {table} WHERE {key} = ?", (session,))

    def lease(self, pid: int, now: float) -> bool:
        """One engine process runs the sessions. Another one may take over when it has been silent for 30 seconds."""
        with closing(self._conn()) as c, c:
            c.execute("INSERT INTO worker VALUES (1, ?, ?) ON CONFLICT (one) DO UPDATE SET pid = excluded.pid, at = excluded.at "
                      "WHERE worker.pid = excluded.pid OR worker.at < excluded.at - 30", (pid, now))
            return c.execute("SELECT pid FROM worker").fetchone()[0] == pid

    def release(self, pid: int) -> None:
        with closing(self._conn()) as c, c:
            c.execute("DELETE FROM worker WHERE pid = ?", (pid,))


# -------------------------------------------------------------------- one session
class Changed(RuntimeError):
    """A replay no longer gives the trades that were booked."""


SAME = ("trade_id", "symbol", "sleeve", "ts", "kind", "side", "lots", "price")


def trading_day(ts: int) -> int:
    local = pd.Timestamp(ts, unit="ns", tz="UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
    return int(local.normalize().value // DAY)


def finer(tf: str) -> str | None:
    return FINER["mt5"].get(tf)


def wanted(parts: list[dict[str, Any]], opened: int) -> dict[tuple[str, str], int]:
    """The bars a session needs and the moment each series starts at."""
    today, out = trading_day(opened), {}
    for p in parts:
        cfg = RunConfig(**p["config"])
        strategy = get_strategy(cfg.strategy)(cfg.params, cfg.timeframe)
        back = math.ceil(strategy.warmup_days() * 1.6) + 10
        if cfg.timeframe != "1d":
            back = max(back, HISTORY)
        for s in cfg.markets:
            for tf, days in ((cfg.timeframe, back), (finer(cfg.timeframe), 3)):
                if tf:
                    out[s, tf] = min(out.get((s, tf), NEVER * DAY), (today - days) * DAY)
    return out


class Live:
    """One running session in memory."""

    def __init__(self, row: dict[str, Any], store: PaperStore):
        self.id, self.opened, self.config, self.store = row["id"], row["opened"], row["config"], store
        self.parts = self.config["parts"]
        self.runs = [RunConfig(**p["config"]) for p in self.parts]
        self.since = wanted(self.parts, self.opened)
        self.tapes = {k: store.tape(self.id, *k) for k in self.since}
        self.booked = store.legs(self.id)
        self.engine: LiveEngine | None = None

    def wants(self) -> dict[tuple[str, str], int]:
        return {k: t.last if t.n else self.since[k] for k, t in self.tapes.items()}

    def take(self, poll: Poll) -> bool:
        """Store what is new. True when a strategy's bar has ended or started."""
        main = {(s, r.timeframe) for r in self.runs for s in r.markets}
        fresh, begun, moved = [], [], self.engine is None
        for k, tape in self.tapes.items():
            b = poll.done.get(k)
            added = tape.add(b) if b is not None else None
            started = k in poll.forming and tape.shape(poll.forming[k])
            if started:
                begun.append(poll.forming[k])
            if added is not None and len(added):
                fresh.append(added)
            moved |= k in main and (started or bool(added is not None and len(added)))
        if fresh or begun:
            self.store.add_bars(self.id, fresh, begun)
        return moved

    def replay(self) -> LiveEngine:
        sleeves, complete = [], {}
        for n, (p, r) in enumerate(zip(self.parts, self.runs, strict=True)):
            bars = {s: self.tapes[s, r.timeframe].bars() for s in r.markets}
            detail = {s: self.tapes[s, f].bars() for s in r.markets} if (f := finer(r.timeframe)) else {}
            inst = {s: Instrument(**i) for s, i in p["instruments"].items()}
            sleeves.append(Sleeve(p["name"], r, p["share"], bars, inst, detail, use_data_spread=True))
            complete.update({f"{n}:{s}": self.tapes[s, r.timeframe].n for s in r.markets})
        e = LiveEngine(sleeves, opened=self.opened, complete=complete, capital=self.config["capital"],
                       start_day=trading_day(self.opened), limits=Limits(**self.config["limits"]))
        e.play()
        self._verify(e.legs)
        self.engine = e
        return e

    def _verify(self, legs: list[dict[str, Any]]) -> None:
        same = len(legs) >= len(self.booked) and all(
            old[k] == new[k] if not isinstance(old[k], float) else math.isclose(old[k], new[k], rel_tol=1e-9, abs_tol=1e-9)
            for old, new in zip(self.booked, legs, strict=False) for k in SAME)
        if not same:
            raise Changed("The same prices no longer give the trades recorded here, so a strategy or the engine has been changed since. "
                          "The session has ended and its record is kept. Start a new one to trade the new version.")

    def look(self, now: int) -> LiveEngine:
        """The account at this moment, including the bars in progress."""
        for key, m in self.engine.markets.items():
            n, s = key.split(":", 1)
            if fine := finer(self.runs[int(n)].timeframe):
                m.detail = self.tapes[s, fine].bars()
        return self.engine.peek(now)

    def book(self, now: int, ticks: Callable[[str, int, int], Any], *, everything: bool = False) -> None:
        """Save fills that can no longer change, each with the broker's quote at that moment."""
        for n, leg in enumerate(self.engine.legs[len(self.booked):], len(self.booked)):
            if leg["at"] > now - BOOK_AFTER and not everything:
                break
            earlier = [x for x in self.booked if x["trade_id"] == leg["trade_id"] and x["quote"]]
            lo, hi = leg["span"]
            try:
                found = ticks(leg["symbol"], lo, min(hi, now)) if leg["reason"] != "end_of_test" else None
            except NotReady:
                found = None
            quote = confirm(leg, found, earlier[-1]["quote"]["ts"] if earlier else 0)
            self.store.book(self.id, n, leg, now, quote)
            self.booked.append({**leg, "seen": now, "quote": quote})

    # ------------------------------------------------------------ what the page shows
    def view(self, e: LiveEngine, now: int, quotes: dict[str, Any]) -> dict[str, Any]:
        c, capital = self.config, self.config["capital"]
        quotes_of: dict[int, list[dict[str, Any]]] = {}
        for leg in self.booked:
            quotes_of.setdefault(leg["trade_id"], []).append(leg)
        positions, orders, trades = [], [], []
        for m in e.markets.values():
            pos = m.state.position
            if pos is not None:
                positions.append({"trade": m.trade.id, "sleeve": m.owner, "symbol": m.symbol, "side": pos.side, "lots": pos.lots,
                                  "entry_ts": m.trade.entry_ts, "entry_price": m.leg_price, "stop": pos.stop, "target": pos.target,
                                  "price": m.mark, "open_result": e._open_pnl(m, m.mark), "risk": e.open_risk(m)})
            orders += [{"sleeve": m.owner, "symbol": m.symbol, "side": o.side, "kind": o.kind, "lots": o.lots, "level": o.level,
                        "stop": o.stop_level, "target": o.target_level, "setup": o.tag} for o in m.state.orders if pos is None]
        for t in e.trades:
            n, symbol = t.symbol.split(":", 1)
            legs = quotes_of.get(t.id, [])
            size = t.lots * self.parts[int(n)]["instruments"][symbol]["contract_size"]
            # positive: the real quote was worse than the engine's price
            gaps = [(1 if x["side"] == "buy" else -1) * (x["quote"]["price"] - x["price"]) * size for x in legs if x["quote"]]
            count = sum(x["reason"] != "end_of_test" for x in legs)
            trades.append({"id": t.id, "sleeve": int(n), "symbol": symbol, "side": t.side, "lots": t.lots, "entry_ts": t.entry_ts,
                           "entry_price": t.entry_price, "exit_ts": t.exit_ts, "exit_price": t.exit_price, "exit_reason": t.exit_reason,
                           "net": t.net, "r": t.r, "risk": t.risk, "equity_at_entry": t.equity_at_entry, "closed": t.closed, "setup": t.setup,
                           "late": any(x["seen"] - x["at"] > LIVE_WITHIN for x in legs),
                           "slip": sum(gaps) if gaps and len(gaps) == count else None})
        closed = [t for t in trades if t["closed"]]
        sleeves = []
        for n, (p, r) in enumerate(zip(self.parts, self.runs, strict=True)):
            own = [t for t in closed if t["sleeve"] == n]
            counts = e.by_sleeve[n]
            sleeves.append({
                "run_id": p["run_id"], "name": p["name"], "strategy": r.strategy, "strategy_name": get_strategy(r.strategy).name,
                "timeframe": r.timeframe, "markets": r.markets, "share_pct": p["share"] * 100, "trades": len(own),
                "win_rate_pct": 100 * sum(t["net"] > 0 for t in own) / len(own) if own else None,
                "net_profit": (e.results[n][-1] if e.results[n] else 0.0),
                "refused": sum(v for k, v in counts.items() if k.startswith("REFUSED_")) + counts["MARGIN_REJECTED"],
                "too_small": counts["TOO_SMALL"], "backtest": compare(p["reference"], own, p["share"])})
        rules = c.get("prop_rules")
        checked = [t["slip"] for t in trades if t["slip"] is not None]
        curve = e.curve if len(e.curve) < 1500 else e.curve[::len(e.curve) // 1500 + 1] + e.curve[-1:]
        high = np.maximum.accumulate([capital, *(v for _, v in e.curve)])
        return jsonable({
            "now": now, "capital": capital, "equity": e.equity_now, "balance": e.balance, "day_start": e.day_base,
            "margin": e.margin_now, "max_drawdown_pct": float(((high - np.array([capital, *(v for _, v in e.curve)])) / high).max() * 100),
            "positions": positions, "orders": orders, "trades": trades, "sleeves": sleeves, "quotes": quotes,
            "curve": {"ts": [t for t, _ in curve], "equity": [v for _, v in curve]},
            "ticks": {"trades": len(checked), "average": float(np.mean(checked)) if checked else None},
            "prop": {"firm": presets.prop_firm(c["prop_firm"]) if c.get("prop_firm") else None, "rules": rules,
                     "check": analytics.prop_check(e.eq, rules, capital)} if rules and e.eq["day"] else None})


# -------------------------------------------------------------------- all sessions
class PaperDesk:
    """Runs every open session in one background thread."""

    def __init__(self, store: PaperStore, feed: Any = None, every: float = 5):
        self.store, self.feed, self.every = store, feed or Mt5Feed(), every
        self.live: dict[str, Live] = {}
        self.views: dict[str, dict[str, Any]] = {}
        self.messages: dict[str, str | None] = {}
        self.lock = threading.RLock()  # the thread and the page's requests take turns
        self.wake, self.quit = threading.Event(), threading.Event()
        self.thread: threading.Thread | None = None

    def start(self) -> None:
        self.quit.clear()
        self.thread = threading.Thread(target=self._loop, name="paper", daemon=True)
        self.thread.start()

    def close(self) -> None:
        self.quit.set()
        self.wake.set()
        if self.thread is not None:
            self.thread.join(timeout=10)
        self.store.release(os.getpid())

    def _loop(self) -> None:
        while not self.quit.is_set():
            wait = self.every
            try:
                open_ = [s for s in self.store.sessions() if s["status"] in ("running", "stopping")]
                if open_ and self.store.lease(os.getpid(), time.time()):
                    for s in open_:
                        if not self.quit.is_set():
                            self.step(s)
                    if all(self.messages.get(s["id"]) for s in open_):
                        wait = self.every * 3  # nothing to read at the moment
            except Exception:
                log.exception("paper trading loop")
            self.wake.wait(wait)
            self.wake.clear()

    # ------------------------------------------------------------ work
    def step(self, row: dict[str, Any]) -> None:
        sid = row["id"]
        with self.lock:
            try:
                live = self.live.get(sid) or self.live.setdefault(sid, Live(row, self.store))
                try:
                    poll = self.feed.poll(live.wants())
                except NotReady:
                    if row["status"] != "stopping":
                        raise
                    poll = Poll(time.time_ns(), {}, {}, {})  # end it with the prices already saved
                moved = live.take(poll)
                if moved or row["status"] == "stopping":
                    live.replay()
                    live.book(poll.now, self.feed.ticks)
                elif len(live.engine.legs) > len(live.booked):
                    live.book(poll.now, self.feed.ticks)
                e = live.look(poll.now)
                if row["status"] == "stopping":
                    self._end(live, e, poll)
                    return
                self.views[sid] = live.view(e, poll.now, poll.quotes)
                self.messages[sid] = None
                if moved:
                    self.store.set(sid, view=json.dumps(self.views[sid], allow_nan=False))
            except NotReady as e:
                self.messages[sid] = str(e)
            except (Changed, DataError, ValueError) as e:
                self._fail(sid, str(e))
            except Exception:
                log.exception("paper session %s", sid)
                self.messages[sid] = "Something went wrong in the engine. It tries again every few seconds; the details are in its terminal window."

    def _end(self, live: Live, e: LiveEngine, poll: Poll) -> None:
        e._finish()
        for r, total in zip(e.results, e.booked, strict=True):
            if r:
                r[-1] = total
        e.curve.append((poll.now, e.equity_now))
        live.engine = e
        live.book(poll.now, self.feed.ticks, everything=True)
        self.store.set(live.id, view=json.dumps(live.view(e, poll.now, {}), allow_nan=False), status="stopped")
        self._forget(live.id)

    def _fail(self, sid: str, why: str) -> None:
        view = self.views.get(sid) or self.store.view(sid) or {}
        self.store.set(sid, view=json.dumps({**view, "ended": why}, allow_nan=False), status="ended")
        self._forget(sid)

    def _forget(self, sid: str) -> None:
        for d in (self.live, self.views, self.messages):
            d.pop(sid, None)

    # ------------------------------------------------------------ requests
    def open(self, cfg: PaperConfig, sources: list[tuple[dict[str, Any], float]], limits: Limits, title: str,
             note: Callable[[float, str], None] = lambda p, m: None) -> str:
        """`sources` holds (saved report, share of the account). Downloads the history and starts the session."""
        parts = [{"run_id": r["id"], "name": r["name"], "share": share,
                  "config": {**RunConfig(**r["config"]).model_dump(mode="json"), "source": "mt5", "prop_firm": None, "prop_rules": None},
                  "reference": reference(r)} for r, share in sources]
        note(0.1, "Loading recent bars from MetaTrader 5")
        began = time.time_ns()
        wants = wanted(parts, began)
        for attempt in range(7):
            try:
                with self.lock:
                    poll = self.feed.poll(wants)
                break
            except NotReady as e:
                # a market that MT5 has just been asked for needs a few seconds
                if "still loading" not in str(e) or attempt == 6:
                    raise DataError(str(e)) from e
                note(0.1 + 0.1 * attempt, str(e))
                time.sleep(3)
        for k, b in poll.done.items():
            if b is None or not len(b):
                raise DataError(f"MT5 has no recent {k[1]} bars for {MARKETS[k[0]].name}.")
        warnings = []
        for p, (r, _) in zip(parts, sources, strict=True):
            run = RunConfig(**p["config"])
            bars = {s: poll.done[s, run.timeframe] for s in run.markets}
            if cfg.broker:
                inst = instruments(run.model_copy(update={"broker": cfg.broker, "costs": {}}), bars)
            else:
                inst = {s: Instrument(**{k: v for k, v in r["instruments"][s].items() if k in Instrument.__dataclass_fields__})
                        for s in run.markets}
            p["instruments"] = {s: vars(i) for s, i in inst.items()}
            need = get_strategy(run.strategy)(run.params, run.timeframe).warmup_days()
            for s, b in bars.items():
                have = len(np.unique(b.day)) - 1
                if have < need:
                    warnings.append(["high", f"{p['name']}: {MARKETS[s].name} has {have} past days and needs {need} before its first signal."])
            today = trading_day(began)
            warnings += [[level, f"{p['name']}: {text}"] for level, text in get_strategy(run.strategy)(run.params, run.timeframe).notes(today, today + 60)]
            if r["config"]["source"] == "yahoo":
                warnings.append(["medium", f"{p['name']} was tested on Yahoo prices. MT5 prices and hours differ, so its signals can fall on other days."])
            if run.timeframe == "1d":
                warnings.append(["info", f"{p['name']} uses daily bars, so its first orders come with the next trading day at 17:00 New York."])
        config = {"parts": parts, "capital": cfg.capital, "limits": limits.model_dump(), "broker": cfg.broker, "prop_firm": cfg.prop_firm,
                  "broker_name": presets.broker(cfg.broker)["name"] if cfg.broker else " / ".join(dict.fromkeys(p["reference"]["broker_name"] for p in parts)),
                  "prop_rules": cfg.prop_rules.model_dump() if cfg.prop_rules else None, "warnings": warnings,
                  "account": getattr(self.feed, "account", {})}
        note(0.9, "Starting the session")
        new = self.store.create(cfg.name.strip() or title, time.time_ns(), config, [b for b in poll.done.values()])
        self.wake.set()
        return new

    def stop(self, sid: str) -> None:
        if self.store.session(sid)["status"] == "running":
            self.store.set(sid, status="stopping")
            self.wake.set()

    def delete(self, sid: str) -> None:
        self.store.session(sid)
        with self.lock:
            self.store.delete(sid)
            self._forget(sid)

    def card(self, row: dict[str, Any], view: dict[str, Any] | None) -> dict[str, Any]:
        c, v = row["config"], view or {}
        return {"id": row["id"], "created": row["created"], "name": row["name"], "status": row["status"], "opened": row["opened"],
                "message": self.messages.get(row["id"]), "capital": c["capital"], "strategies": [p["name"] for p in c["parts"]],
                "equity": v.get("equity"), "open": len(v.get("positions", [])), "trades": sum(t["closed"] for t in v.get("trades", [])),
                "prop": ((v.get("prop") or {}).get("check") or {}).get("result")}

    def list(self) -> list[dict[str, Any]]:
        return [self.card(r, self.views.get(r["id"]) or self.store.view(r["id"])) for r in self.store.sessions()]

    def show(self, sid: str) -> dict[str, Any]:
        row = self.store.session(sid)
        view = self.views.get(sid) or self.store.view(sid)
        c = row["config"]
        setup = {k: c[k] for k in ("limits", "broker_name", "prop_firm", "warnings", "account")}
        return {**self.card(row, view), "setup": setup, "start_day": day_to_iso(trading_day(row["opened"])), "view": view}


__all__ = ["TF_MINUTES", "PaperConfig", "PaperDesk", "PaperStore"]
