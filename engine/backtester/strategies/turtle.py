"""Revelio Trading's long-only Turtle System 1 adaptation (video H_w4c63UF2c)."""

from __future__ import annotations

from typing import Any

import numpy as np

from ..bars import TF_MINUTES, Days
from ..engine import Context
from ..fills import EntryOrder, Fill
from .base import Param, Strategy, minutes


class Turtle(Strategy):
    slug = "revelio-turtle"
    video_id = "H_w4c63UF2c"
    name = "Revelio Turtle breakout"
    summary = ("Buy when price trades above the highest price of the last 20 completed days. Exit at the first of a fixed "
               "2 ATR stop or the lowest price of the last 10 days. No profit target, long only.")
    markets = ("US500", "USTEC", "XAUUSD", "XAGUSD", "BTCUSD")
    timeframes = ("1d", "1h", "30m", "15m", "5m", "1m")
    default_timeframe = "1d"
    default_years = 10.7
    range_note = ("About 32 trades a year across five markets, so it needs years of data. The video tests 10.7 years. "
                  "Six months would give roughly 16 trades.")
    params = (
        Param("mode", "Version", "choice", "overnight", "The video tests both. Day trading needs intraday bars.",
              choices=(("overnight", "Hold overnight"), ("day_trading", "Flat at the daily close"))),
        Param("entry_days", "Entry lookback (days)", "int", 20, "Buy above the highest price of this many completed days.",
              min=2, max=250, step=1, grid=(10, 20, 30, 40, 55)),
        Param("exit_days", "Trailing-stop lookback (days)", "int", 10,
              "Exit at the lowest price of this many completed days.", min=1, max=120, step=1, grid=(5, 10, 20)),
        Param("atr_mult", "Fixed stop (ATR multiple)", "float", 2.0, "Distance of the fixed stop below the entry price.",
              min=0.25, max=10, step=0.25, grid=(1.5, 2.0, 3.0)),
        Param("atr_days", "ATR length (days)", "int", 20, "Wilder average, as the published indicator uses.",
              min=2, max=100, step=1),
        Param("risk_pct", "Risk per trade (%)", "float", 2.0,
              "Percent of the risk basis lost if the fixed stop fills at its level.", min=0.05, max=10, step=0.05),
        Param("risk_basis", "Risk measured on", "choice", "high_water", "The video uses the highest equity ever reached.",
              choices=(("high_water", "Highest equity reached"), ("equity", "Current equity"), ("initial", "Starting capital"))),
        Param("close_time", "Daily close (New York)", "time", "16:30", "Positions close at this time.",
              show_when=("mode", "day_trading")),
        Param("reopen_time", "Reopen (New York)", "time", "18:00", "Reopens only if price is still above the stop.",
              show_when=("mode", "day_trading")),
        Param("once_per_day", "One breakout entry a day per market", "bool", True,
              "After a stop-out, wait for the next trading day before a new breakout entry.", source="assumption"),
    )
    assumptions = (
        "Entry triggers one tick above the prior high. The video says “above” and names no buffer; the original Turtle rules use one tick.",
        "Lots are sized on the 2 ATR stop, even on days when the 10-day low is the closer stop.",
        "Equity for the high-water mark includes open profit at each bar’s close.",
        "One breakout entry a day per market.",
        "In the day-trading version the reopened position keeps its lots and its original fixed stop, and counts as "
        "the same trade.",
        "If a bar covers the daily close time, the position closes at that bar’s open. On 1h bars, 4:30 p.m. becomes 4:00 p.m.",
        "On days the market shuts early, the day-trading version closes at the last price before the break.",
    )
    benchmark = {
        "label": "Video’s overnight backtest, $100,000, 2016 to October 2026",
        "note": "His feed, contract sizes, spread and swap rates are unpublished, so compare the shape of the result, not the exact number.",
        "metrics": {"cagr_pct": 27.3, "max_drawdown_pct": 37.6, "profit_factor": 1.88, "sharpe": 1.04, "trades": 346,
                    "win_rate_pct": 45.0},
        "day_trading": {"cagr_pct": 31.2, "max_drawdown_pct": 37.9, "profit_factor": 2.11, "sharpe": 1.31},
        "trades_by_market": {"BTCUSD": 66, "US500": 70, "USTEC": 79, "XAUUSD": 64, "XAGUSD": 67},
    }

    def check(self) -> None:
        if self.p["mode"] == "day_trading":
            if self.timeframe == "1d":
                raise ValueError("The day-trading version needs intraday bars. Choose 1h or smaller.")
            if minutes(self.p["close_time"]) >= minutes(self.p["reopen_time"]):
                raise ValueError("The reopen time must be later than the daily close time.")

    def warmup_days(self) -> int:
        # Wilder's average needs several lengths before its starting value stops mattering
        return max(self.p["entry_days"], self.p["exit_days"], self.p["atr_days"] * 5) + 1

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.initial = ctx.equity
        self.fixed: dict[str, float] = {}  # fixed stop of the open trade
        self.paused: dict[str, float] = {}  # lots to reopen after the daily break
        self.setup: dict[str, tuple[float, float, float] | None] = {s: None for s in symbols}
        self.waiting: set[str] = set()  # markets whose breakout order still has to be placed
        self.too_small: dict[str, dict[str, float]] = {}
        self.day_mode = self.p["mode"] == "day_trading"
        self.close_min, self.reopen_min = minutes(self.p["close_time"]), minutes(self.p["reopen_time"])
        self.tf = TF_MINUTES[self.timeframe]

    # ---------------------------------------------------------------- once a day
    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        p = self.p
        level, trail = ctx.highest(symbol, p["entry_days"]), ctx.lowest(symbol, p["exit_days"])
        atr = ctx.atr(symbol, p["atr_days"])
        ctx.cancel_entries(symbol)
        self.setup[symbol] = None
        self.waiting.discard(symbol)
        self.too_small.pop(symbol, None)
        if level is None or trail is None or not atr or ctx.completed_days(symbol) < self.warmup_days():
            return
        self.setup[symbol] = (level, trail, atr * p["atr_mult"])
        self.waiting.add(symbol)
        if ctx.position(symbol) is not None:
            self._trail(ctx, symbol)

    def _stop(self, symbol: str) -> tuple[float, str]:
        setup, fixed = self.setup[symbol], self.fixed[symbol]
        if setup is not None and setup[1] > fixed:
            return setup[1], "trailing_stop"
        return fixed, "atr_stop"

    def _trail(self, ctx: Context, symbol: str) -> None:
        level, tag = self._stop(symbol)
        ctx.move_stop(symbol, level, tag)

    # ---------------------------------------------------------------- every bar
    def on_bar_open(self, ctx: Context, symbol: str) -> None:
        if self.day_mode:
            start = ctx.minute(symbol)
            if start < self.reopen_min and start + self.tf > self.close_min:
                ctx.cancel_entries(symbol)
                pos = ctx.position(symbol)
                if pos is not None:
                    self.paused[symbol] = pos.lots
                    ctx.close(symbol, "daily_close", keep_trade_open=True)
                return
            if ctx.is_last_bar_of_day(symbol):
                ctx.close_at_end(symbol, "daily_close", keep_trade_open=True)  # early close: no bar reaches the close time
            if symbol in self.paused:
                self._reopen(ctx, symbol)
                return
        if symbol in self.waiting and ctx.position(symbol) is None:
            self.waiting.discard(symbol)
            self._breakout(ctx, symbol)

    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        small = self.too_small.get(symbol)
        if small is not None and ctx.bar_high(symbol) >= small["level"]:
            del self.too_small[symbol]
            ctx.log("TOO_SMALL", symbol, **small)

    def _reopen(self, ctx: Context, symbol: str) -> None:
        lots = self.paused.pop(symbol)
        stop, tag = self._stop(symbol)
        if ctx.open_price(symbol) > stop:
            ctx.enter(EntryOrder(symbol, 1, "market", lots, stop_level=stop, tag="reopen", meta={"level_tag": tag}))
        else:
            self.fixed.pop(symbol, None)
            ctx.finish_trade(symbol, "below_stop_at_reopen")

    def _breakout(self, ctx: Context, symbol: str) -> None:
        level, trail, distance = self.setup[symbol]
        level += ctx.instrument(symbol).tick_size  # "above" the high: one tick beyond it, as in the original rules
        basis = {"high_water": ctx.high_water, "equity": ctx.equity, "initial": self.initial}[self.p["risk_basis"]]
        lots = ctx.lots_for_risk(symbol, basis * self.p["risk_pct"] / 100, distance)
        if lots <= 0:
            # the risk amount buys less than the smallest lot: a breakout today is recorded as a missed trade
            self.too_small[symbol] = {"level": level, "risk": round(basis * self.p["risk_pct"] / 100, 2),
                                      "stop_distance": round(distance, 6)}
            return
        ctx.enter(EntryOrder(symbol, 1, "stop", lots, level=level, stop_distance=distance, stop_level=trail,
                             on_chart=True, tag="breakout",
                             meta={"distance_tag": "atr_stop", "level_tag": "trailing_stop", "distance": distance}))

    def on_fill(self, ctx: Context, symbol: str, fill: Fill) -> None:
        if fill.kind == "entry" and fill.tag == "breakout":
            self.fixed[symbol] = fill.price - fill.order.meta["distance"]
        elif fill.tag == "daily_close":
            self.paused[symbol] = fill.lots
        elif fill.kind == "exit":
            self.fixed.pop(symbol, None)
            if not self.p["once_per_day"] and self.setup[symbol] is not None:
                self.waiting.add(symbol)

    # ---------------------------------------------------------------- chart
    def chart_lines(self, days: Days) -> list[dict[str, Any]]:
        shift = lambda a: np.r_[np.nan, a[:-1]] if len(a) else a  # noqa: E731
        return [{"name": f"{self.p['entry_days']}-day high", "color": "#2f7d4f", "values": shift(days.highest(self.p["entry_days"]))},
                {"name": f"{self.p['exit_days']}-day low", "color": "#c77b30", "values": shift(days.lowest(self.p["exit_days"]))}]
