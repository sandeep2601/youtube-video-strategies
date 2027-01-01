"""Live prices from an open MetaTrader 5 terminal. This module only reads: it has no code that could send an order.

MT5 can answer with old bars right after a market is first asked for, and it stamps everything in broker server time.
So every answer is checked against the newest quote, and a bar counts as complete only when the broker's own clock has
passed its end.
"""

from __future__ import annotations

import subprocess
import sys
import time
from collections import deque
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

import numpy as np
import pandas as pd

from . import data
from .bars import NY, TF_MINUTES, Bars
from .data import MARKETS, DataError, clean, clock_gaps, european_weeks, mt5_symbol, server_to_utc

NS = 1_000_000_000
SETTLE = 2  # seconds after a bar's end before it counts as complete
QUIET = 300  # the same when no market has a fresh quote, in case the connection has just dropped
CLOCK_MARKET = "BTCUSD"  # quoted around the clock, so it shows the server's time while other markets are shut


class NotReady(RuntimeError):
    """Live data cannot be trusted right now. The text says why; trying again later is enough."""


@dataclass
class Poll:
    now: int  # UTC nanoseconds by the broker's clock
    done: dict[tuple[str, str], Bars]  # new complete bars
    forming: dict[tuple[str, str], Bars | None]  # the bar in progress
    quotes: dict[str, dict[str, Any]]


def terminal_running() -> bool:
    """`initialize` would open a closed terminal. A background check must not do that to the user."""
    if sys.platform != "win32":
        return False
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq terminal64.exe", "/NH"], capture_output=True, text=True,
                         creationflags=subprocess.CREATE_NO_WINDOW, check=False)
    return "terminal64.exe" in out.stdout.lower()


def offsets(now: float) -> tuple[int, int]:
    """Seconds the server is ahead of UTC on New York + 7 hours, and on European time."""
    t = pd.Timestamp(now, unit="s", tz="UTC")
    return int(t.tz_convert(NY).utcoffset().total_seconds()) + 7 * 3600, int(t.tz_convert("Europe/Athens").utcoffset().total_seconds())


class Mt5Feed:
    def __init__(self) -> None:
        self.mt5: Any = None
        self.names: dict[str, str] = {}
        self.leads: deque[float] = deque(maxlen=60)
        self.offset = 0
        self.european: tuple[Any, list] = (None, [])
        self.account: dict[str, Any] = {}

    # ------------------------------------------------------------ connection
    def connect(self) -> None:
        if self.mt5 is not None and self.mt5.terminal_info() is not None:
            return
        self.mt5, self.names = None, {}
        if not terminal_running():
            raise NotReady("MetaTrader 5 is closed. Open it and log in; the session then catches up by itself.")
        try:
            self.mt5 = data.mt5_connect()
        except DataError as e:
            raise NotReady(str(e)) from e

    def name(self, symbol: str) -> str:
        if symbol not in self.names:
            self.names[symbol] = mt5_symbol(self.mt5, symbol)
            self.mt5.symbol_select(self.names[symbol], True)
        return self.names[symbol]

    # ------------------------------------------------------------ clock
    def _clock(self, ticks: list[Any]) -> tuple[float, bool]:
        """(UTC seconds by the broker's clock, whether any quote is fresh). The computer's clock can be wrong, so its
        distance from the newest quotes is measured and removed."""
        now = time.time()
        plain, europe = offsets(now)
        self.offset = plain
        latest = max((t.time_msc for t in ticks), default=0) / 1000
        for offset in dict.fromkeys((plain, europe)):
            lead = latest - now - offset
            if abs(lead) < 90:
                self.offset = offset
                self.leads.append(lead)
                return now + max(self.leads), True
        if latest - now - plain > 90:
            raise NotReady("The broker’s clock runs differently from what the engine expects, so bar times cannot be trusted.")
        return now, False

    def _european(self, since: float, now: float) -> list:
        key = (int(since // 86_400), int(now // 86_400), self.offset)
        if self.european[0] != key:
            a, b = (datetime.fromtimestamp(x, UTC) for x in (since, now))
            weeks = []
            if clock_gaps(a, b):
                today = pd.Timestamp(now, unit="s").normalize()
                weeks = [w for w in european_weeks(self.mt5, a, b) if not w[0] <= today < w[1]]
                # for the current week the clock itself is the evidence
                weeks += [w for w in clock_gaps(a - timedelta(days=30), b + timedelta(days=30))
                          if w[0] <= today < w[1] and self.offset == offsets(now)[1]]
            self.european = (key, weeks)
        return self.european[1]

    # ------------------------------------------------------------ bars
    def _rates(self, symbol: str, tf: str, since: int, now: float, quoted: float) -> Bars:
        """Bars after `since`, including the one in progress. `quoted` is the server time of a fresh quote read before
        the bars, or 0: a quote newer than the newest bar means that MT5 is still loading."""
        mt5, name = self.mt5, self.name(symbol)
        code = {"1m": mt5.TIMEFRAME_M1, "5m": mt5.TIMEFRAME_M5, "15m": mt5.TIMEFRAME_M15, "30m": mt5.TIMEFRAME_M30,
                "1h": mt5.TIMEFRAME_H1, "4h": mt5.TIMEFRAME_H4, "1d": mt5.TIMEFRAME_D1}[tf]
        cur, end = datetime.fromtimestamp(since // NS, UTC), datetime.fromtimestamp(now, UTC) + timedelta(days=1)
        parts = []
        while cur < end:
            stop = min(end, cur + timedelta(days=30 if tf == "1m" else 360))
            rates = mt5.copy_rates_range(name, code, cur, stop)
            if rates is not None and len(rates):
                part = pd.DataFrame(rates)
                parts.append(part[(part["time"] >= cur.timestamp()) & (part["time"] <= stop.timestamp())])
            cur = stop
        if not sum(map(len, parts)):
            raise NotReady(f"MT5 is still loading {MARKETS[symbol].name} bars.")
        raw = pd.concat(parts).drop_duplicates("time")
        if quoted >= int(raw["time"].max()) + TF_MINUTES[tf] * 60:
            raise NotReady(f"MT5 is still loading {MARKETS[symbol].name} bars.")
        if tf == "1d":
            idx = pd.DatetimeIndex(pd.to_datetime(raw["time"], unit="s")).tz_localize("UTC")
        else:
            idx = server_to_utc(raw["time"].to_numpy(), self._european(since // NS, now))
        df = pd.DataFrame({k: raw[k].to_numpy() for k in ("open", "high", "low", "close")}, index=idx)
        df["volume"] = raw["tick_volume"].to_numpy(dtype=float)
        df["spread"] = raw["spread"].to_numpy(dtype=float) * mt5.symbol_info(name).point
        b = Bars.from_frame(symbol, tf, clean(df)[0])
        return b.slice(int(np.searchsorted(b.ts, since, "right")), len(b))

    def poll(self, wants: dict[tuple[str, str], int]) -> Poll:
        """Everything newer than the last saved bar of each market, judged at one moment."""
        with data._lock:
            self.connect()
            term, acc = self.mt5.terminal_info(), self.mt5.account_info()
            if term is None or acc is None:
                raise NotReady("MetaTrader 5 is open but no account is logged in.")
            if not term.connected:
                raise NotReady("MetaTrader 5 has lost its connection to the broker.")
            self.account = {"company": acc.company, "server": acc.server}
            symbols = sorted({s for s, _ in wants})
            watch = symbols + ([CLOCK_MARKET] if CLOCK_MARKET not in symbols and mt5_symbol_known(self, CLOCK_MARKET) else [])
            ticks = {s: self.mt5.symbol_info_tick(self.name(s)) for s in watch}
            now, fresh = self._clock([t for t in ticks.values() if t])
            sure = now - (SETTLE if fresh else QUIET)
            quotes = {s: {"bid": t.bid, "ask": t.ask, "ts": int((t.time_msc / 1000 - self.offset) * NS),
                          "fresh": now - (t.time_msc / 1000 - self.offset) < 120} for s, t in ticks.items() if s in symbols and t}
            done, forming = {}, {}
            for (symbol, tf), since in wants.items():
                live = quotes.get(symbol, {}).get("fresh")
                b = self._rates(symbol, tf, since, now, ticks[symbol].time if live else 0)
                # daily bars carry the server's date, so they are judged in server time
                ends = (b.ts + b.tf_ns) / NS - (self.offset if tf == "1d" else 0)
                n = int(np.searchsorted(ends, sure, "right"))
                done[symbol, tf], forming[symbol, tf] = b.slice(0, n), b.slice(n, n + 1) if n < len(b) else None
            return Poll(int(now * NS), done, forming, quotes)

    # ------------------------------------------------------------ ticks
    def ticks(self, symbol: str, start: int, end: int) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
        """(UTC nanoseconds, bid, ask) of every quote from start to end."""
        with data._lock:
            self.connect()
            shift = offsets(start / NS)[0]
            weeks = self._european(start / NS, end / NS)
            at = pd.Timestamp(start + shift * NS)
            if any(a <= at < b for a, b in weeks):
                shift = offsets(start / NS)[1]
            span = (datetime.fromtimestamp(x / NS + shift, UTC) for x in (start, end))
            t = self.mt5.copy_ticks_range(self.name(symbol), *span, self.mt5.COPY_TICKS_INFO)
        if t is None or not len(t):
            return None
        ts = t["time_msc"].astype(np.int64) * 1_000_000 - shift * NS
        ok = (ts >= start) & (ts <= end) & (t["bid"] > 0) & (t["ask"] > 0)
        return (ts[ok], t["bid"][ok], t["ask"][ok]) if ok.any() else None


def mt5_symbol_known(feed: Mt5Feed, symbol: str) -> bool:
    try:
        feed.name(symbol)
    except DataError:
        return False
    return True


__all__ = ["Mt5Feed", "NotReady", "Poll"]
