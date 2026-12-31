"""Lewis Jackson's three-state Markov regime signal (video ZVMTeDBmSrI).

The rule follows the code published with the video, github.com/jackson-video-resources/markov-hedge-fund-method:
label each day from its trailing return, count the moves between labels, and trade the sign of
P(bull tomorrow) - P(bear tomorrow).
"""

from __future__ import annotations

from typing import Any

import numpy as np

from ..bars import Days
from ..engine import Context
from ..fills import EntryOrder
from ..hmm import hidden_labels
from .base import Param, Strategy

BEAR, SIDEWAYS, BULL = 0, 1, 2


def regime_labels(close: np.ndarray, window: int, threshold_pct: float) -> np.ndarray:
    """State of each day from its trailing return; -1 while there is not enough history."""
    out = np.full(len(close), -1, dtype=np.int64)
    if len(close) > window:
        change = close[window:] / close[:-window] - 1
        cut = threshold_pct / 100
        out[window:] = np.where(change > cut, BULL, np.where(change < -cut, BEAR, SIDEWAYS))
    return out


def regime_signal(close: np.ndarray, window: int, threshold_pct: float, min_train: int) -> np.ndarray:
    """P(bull next) - P(bear next) at each close, from the moves counted before that day. NaN until `min_train`
    labelled days exist. As in the published test, the move into the current day is not counted yet."""
    out = np.full(len(close), np.nan)
    lab = regime_labels(close, window, threshold_pct)[window:]
    if len(lab) <= min_train:
        return out
    moves = np.zeros((len(lab), 3, 3))  # moves[t]: the single move from day t - 1 to day t
    moves[np.arange(1, len(lab)), lab[:-1], lab[1:]] = 1
    seen = np.cumsum(moves, axis=0)
    t = np.arange(min_train, len(lab))
    row = seen[t - 1, lab[t]]
    total = row.sum(axis=1)
    out[window + t] = (row[:, BULL] - row[:, BEAR]) / np.where(total == 0, 1, total)
    return out


class Markov(Strategy):
    slug = "markov-regime"
    video_id = "ZVMTeDBmSrI"
    name = "Markov regime signal"
    summary = ("Call each day bull, bear or sideways from its 20-day return, and count how often one state follows another. "
               "Go long when a bull day is more likely than a bear day tomorrow, and short when it is less likely.")
    markets = ("US500", "BTCUSD")
    timeframes = ("1d",)
    default_timeframe = "1d"
    default_years = 10
    range_note = ("The video’s own demo uses 10 years. Expect about 40 trades a year with both markets. The matrix also "
                  "needs more than a year of earlier data before the first trade.")
    params = (
        Param("window", "Return lookback (days)", "int", 20, "A day’s state comes from the return over this many days.",
              min=2, max=250, step=1, grid=(10, 20, 30, 40)),
        Param("threshold_pct", "Bull and bear cut (%)", "float", 5.0,
              "Above this return is bull, below minus this is bear, and between them is sideways.",
              min=0.1, max=50, step=0.1, grid=(3.0, 5.0, 7.0)),
        Param("min_train", "Days counted before the first trade", "int", 252, "The published code uses 252.",
              min=60, max=2000, step=1),
        Param("direction", "Direction", "choice", "both", "The video treats a negative signal as a short.",
              choices=(("both", "Long and short"), ("long", "Long only"))),
        Param("sizing", "Position size", "choice", "full",
              "The published test always uses full size. In the video he says a bigger gap means a bigger position.",
              choices=(("full", "Always full size"), ("signal", "Scaled by the signal"))),
        Param("exposure_pct", "Full size (% of equity)", "float", 100.0,
              "Total position value, shared equally between the chosen markets.", min=1, max=500, step=1),
        Param("confirm", "Hidden Markov check", "choice", "off",
              "His “green light”: trade only while a hidden Markov model gives the day the same label.",
              choices=(("off", "Off"), ("agree", "Labels must agree"))),
        Param("resize_pct", "Resize when off target by (%)", "float", 25.0,
              "The published test resets the size every day for free. Here a position is closed and reopened when its size "
              "is this far from the target.", min=5, max=500, step=5, source="assumption"),
    )
    assumptions = (
        "The rules come from the code published with the video: simple 20-day return, one cut for bull and bear, and a "
        "matrix recounted every day from earlier days only.",
        "The signal is read at the close and traded at the next open. The published test trades at that same close, which "
        "is not possible in practice.",
        "There is no stop, because neither the video nor the code has one. Results in R are not available.",
        "With several markets, each gets an equal share of the full size.",
        "The hidden Markov model is refitted every 21 days on past returns only. The video fits it once on all history, "
        "which would look into the future in a backtest.",
        "Index prices leave out dividends, which would help long positions and hurt short ones.",
    )

    def warmup_days(self) -> int:
        return self.p["window"] + self.p["min_train"] + 1

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.share = self.p["exposure_pct"] / 100 / max(1, len(symbols))
        self.signals: dict[str, np.ndarray] = {}
        self.missed: dict[str, int] = {}  # side of the last signal that was too small to trade

    def _signal(self, ctx: Context, symbol: str) -> float:
        """Signed size from -1 to 1, from completed days only."""
        p = self.p
        days, n = ctx.days(symbol)
        if symbol not in self.signals:
            # every value uses that day and earlier ones, so the whole series can be prepared once
            signal = regime_signal(days.close, p["window"], p["threshold_pct"], p["min_train"])
            if p["confirm"] == "agree":
                same = hidden_labels(days.close, p["min_train"]) == regime_labels(days.close, p["window"], p["threshold_pct"])
                signal = np.where(same, signal, np.where(np.isnan(signal), np.nan, 0.0))
            self.signals[symbol] = signal
        s = self.signals[symbol][n - 1] if n else np.nan
        if np.isnan(s) or (s < 0 and p["direction"] == "long"):
            return 0.0
        return float(s if p["sizing"] == "signal" else np.sign(s))

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        want, held = self._signal(ctx, symbol), ctx.position(symbol)
        ctx.cancel_entries(symbol)
        if want == 0:
            self.missed.pop(symbol, None)
            if held is not None:
                ctx.close(symbol, "signal_flat")
            return
        side, inst, price = (1 if want > 0 else -1), ctx.instrument(symbol), ctx.open_price(symbol)
        lots = inst.round_lots(max(ctx.equity, 0) * self.share * abs(want) / (price * inst.contract_size))
        if held is not None:
            if held.side != side:
                ctx.close(symbol, "signal_flip")
            elif abs(lots / held.lots - 1) * 100 > self.p["resize_pct"]:
                ctx.close(symbol, "resized")
            else:
                return
        if lots > 0:
            self.missed.pop(symbol, None)
            ctx.enter(EntryOrder(symbol, side, "market", lots, tag="signal"))
        elif self.missed.get(symbol) != side:
            self.missed[symbol] = side
            ctx.log("TOO_SMALL", symbol, side=side, price=round(price, 6))

    def chart_lines(self, days: Days) -> list[dict[str, Any]]:
        w, cut = self.p["window"], self.p["threshold_pct"] / 100
        base = np.full(len(days.close), np.nan)
        base[w:] = days.close[:-w] if len(base) > w else base[w:]
        return [{"name": f"Bull above (+{cut:.1%} in {w} days)", "color": "#2f7d4f", "values": base * (1 + cut)},
                {"name": f"Bear below (−{cut:.1%} in {w} days)", "color": "#a4452c", "values": base * (1 - cut)}]
