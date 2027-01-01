"""Market data: Yahoo Finance and MetaTrader 5 downloads, saved as Parquet and checked for gaps.

Saved bars are reused and extended. A run stores its own copy of the bars it used, so a later download never changes
an old report.
"""

from __future__ import annotations

import json
import threading
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from . import DATA_ROOT
from .bars import NY, TF_MINUTES, Bars, day_to_iso, iso_to_day


@dataclass(frozen=True)
class MarketInfo:
    symbol: str
    name: str
    asset_class: str
    yahoo_daily: str
    yahoo_intraday: str
    mt5_names: tuple[str, ...]
    note: str = ""


MARKETS = {m.symbol: m for m in (
    MarketInfo("US500", "S&P 500", "index", "^GSPC", "ES=F", ("US500", "SPX500", "SP500", "US500Cash", "USA500"),
               "Yahoo daily bars are the cash index in regular hours; Yahoo intraday bars are the futures contract."),
    MarketInfo("USTEC", "Nasdaq 100", "index", "^NDX", "NQ=F", ("USTEC", "NAS100", "US100", "NDX100", "USTECH100"),
               "Yahoo daily bars are the cash index in regular hours; Yahoo intraday bars are the futures contract."),
    MarketInfo("GER40", "DAX 40", "index", "^GDAXI", "^GDAXI", ("DE40", "GER40", "DE30", "GER30", "DAX40", "GDAXI"),
               "Priced in euros. Yahoo bars are the cash index in Frankfurt hours."),
    MarketInfo("XAUUSD", "Gold", "metal", "GC=F", "GC=F", ("XAUUSD", "GOLD"),
               "Yahoo data is the front futures contract. Prices jump when the contract rolls."),
    MarketInfo("XAGUSD", "Silver", "metal", "SI=F", "SI=F", ("XAGUSD", "SILVER"),
               "Yahoo data is the front futures contract. Prices jump when the contract rolls."),
    MarketInfo("USOIL", "Crude oil", "energy", "CL=F", "CL=F", ("WTIUSD", "XTIUSD", "USOIL", "USOUSD", "SpotCrude", "WTI"),
               "Yahoo data is the front futures contract. Prices jump when the contract rolls."),
    MarketInfo("BTCUSD", "Bitcoin", "crypto", "BTC-USD", "BTC-USD", ("BTCUSD", "BITCOIN"), "Trades seven days a week."),
    MarketInfo("ETHUSD", "Ethereum", "crypto", "ETH-USD", "ETH-USD", ("ETHUSD", "ETHEREUM"), "Trades seven days a week."),
)}

# how far back Yahoo serves each bar size, and the longest span of one request (days)
YAHOO_LIMITS = {"1m": (29, 7), "5m": (59, 59), "15m": (59, 59), "30m": (59, 59), "1h": (729, 729), "1d": (None, None)}
SOURCES = {"yahoo": "Yahoo Finance", "mt5": "MetaTrader 5"}
_lock = threading.Lock()


class DataError(RuntimeError):
    """A download or coverage problem, phrased for the user."""


# -------------------------------------------------------------------- Yahoo
def yahoo_symbol(symbol: str, timeframe: str) -> str:
    m = MARKETS[symbol]
    return m.yahoo_daily if timeframe == "1d" else m.yahoo_intraday


def fetch_yahoo(ticker: str, timeframe: str, start: datetime, end: datetime) -> pd.DataFrame:
    import yfinance as yf

    reach, span = YAHOO_LIMITS[timeframe]
    if reach is not None:
        start = max(start, datetime.now(UTC) - timedelta(days=reach))
    frames, cur = [], start
    while cur < end:
        stop = end if span is None else min(end, cur + timedelta(days=span))
        try:
            df = yf.Ticker(ticker).history(interval=timeframe, start=cur, end=stop, prepost=True, auto_adjust=False,
                                           actions=False)
        except Exception as e:  # yfinance raises many types for network and range problems
            raise DataError(f"Yahoo download failed for {ticker} {timeframe}: {e}") from e
        if len(df):
            frames.append(df)
        cur = stop
    if not frames:
        raise DataError(f"Yahoo returned no {timeframe} bars for {ticker} in that period.")
    df = pd.concat(frames)
    df.columns = [c.lower() for c in df.columns]
    return df[["open", "high", "low", "close", "volume"]]


# -------------------------------------------------------------------- MetaTrader 5
def server_to_utc(seconds: np.ndarray, european: list[tuple[pd.Timestamp, pd.Timestamp]] | None = None) -> pd.DatetimeIndex:
    """MT5 stamps bars in broker server time. Most FX/CFD servers run New York time + 7 hours, so that a server day
    starts at 17:00 New York. `european` lists periods in which the server had followed Europe's clock change instead."""
    server = pd.DatetimeIndex(pd.to_datetime(np.asarray(seconds), unit="s"))
    plain = np.zeros(len(server), dtype=bool)
    utc = (server - pd.Timedelta(hours=7)).tz_localize(NY, ambiguous=plain, nonexistent="shift_forward").tz_convert("UTC")
    for start, end in european or ():
        there = (server >= start) & (server < end)
        moved = server.tz_localize("Europe/Athens", ambiguous=plain, nonexistent="shift_forward").tz_convert("UTC")
        utc = utc.where(~there, moved)
    return utc


def clock_gaps(start: datetime, end: datetime) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Weeks between the American and the European clock changes, when Athens is not 7 hours ahead of New York."""
    noon = pd.date_range(start.date(), end.date(), freq="D") + pd.Timedelta(hours=12)
    ahead = noon.tz_localize("Europe/Athens").tz_convert(NY).tz_localize(None)
    odd = noon[(noon - ahead) != pd.Timedelta(hours=7)].normalize()
    groups = np.split(odd, np.flatnonzero(np.diff(odd.to_numpy()) > np.timedelta64(1, "D")) + 1) if len(odd) else []
    return [(g[0], g[-1] + pd.Timedelta(days=1)) for g in groups]


def european_weeks(mt5, start: datetime, end: datetime) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """In those weeks a server is either on New York + 7 or on European time, and brokers have switched between the two.
    The daily pause at 17:00 New York settles it: the 23:00 server hour is empty only on European time."""
    ref = next((n for s in ("US500", "USTEC", "XAUUSD") if (n := mt5_symbol(mt5, s, required=False))), None)
    out = []
    for a, b in clock_gaps(start, end) if ref else ():
        mt5.symbol_select(ref, True)
        rates = mt5.copy_rates_range(ref, mt5.TIMEFRAME_H1, a.tz_localize("UTC").to_pydatetime(), b.tz_localize("UTC").to_pydatetime())
        if rates is None or len(rates) < 20:
            continue
        t = pd.DatetimeIndex(pd.to_datetime(rates["time"], unit="s"))
        t = t[(t >= a) & (t < b) & (t.day_of_week < 5)]
        if len(t) and len(set(t[t.hour == 23].date)) < len(set(t.date)) / 2:
            out.append((a, b))
    return out


def mt5_connect():
    try:
        import MetaTrader5 as mt5
    except ImportError as e:
        raise DataError("The MetaTrader5 package is not installed (Windows only).") from e
    if not mt5.initialize(timeout=30_000):
        code, text = mt5.last_error()
        raise DataError(f"MetaTrader 5 did not connect ({code}: {text}). Open the terminal, log in, then try again.")
    return mt5


def mt5_status() -> dict[str, Any]:
    mt5 = mt5_connect()
    acc, term = mt5.account_info(), mt5.terminal_info()
    if acc is None:
        raise DataError("MetaTrader 5 is open but no account is logged in.")
    found = {}
    for s in MARKETS:
        name = mt5_symbol(mt5, s, required=False)
        found[s] = mt5_spec(mt5, name) if name else None
    return {"company": acc.company, "server": acc.server, "currency": acc.currency, "leverage": acc.leverage,
            "connected": bool(term and term.connected), "max_bars": getattr(term, "maxbars", None), "symbols": found}


def mt5_symbol(mt5, symbol: str, required: bool = True) -> str | None:
    """The account's own name for a market: exact first, then with a broker suffix such as USTEC.k."""
    names = [s.name for s in (mt5.symbols_get() or ())]
    for base in MARKETS[symbol].mt5_names:
        hits = [n for n in names if n.upper() == base.upper()] or sorted(
            (n for n in names if n.upper().startswith(base.upper()) and not n[len(base):len(base) + 1].isdigit()), key=len)
        if hits:
            return hits[0]
    if required:
        raise DataError(f"This MT5 account has no market matching {MARKETS[symbol].name}.")
    return None


def mt5_spec(mt5, name: str) -> dict[str, Any]:
    mt5.symbol_select(name, True)
    i = mt5.symbol_info(name)
    return {"broker_symbol": name, "contract_size": i.trade_contract_size, "min_lot": i.volume_min, "lot_step": i.volume_step,
            "tick_size": i.trade_tick_size or i.point, "spread": i.spread * i.point, "swap_mode": i.swap_mode,
            "swap_long": i.swap_long, "swap_short": i.swap_short, "currency": i.currency_profit}


def fetch_mt5(symbol: str, timeframe: str, start: datetime, end: datetime) -> tuple[pd.DataFrame, dict[str, Any]]:
    mt5 = mt5_connect()
    name = mt5_symbol(mt5, symbol)
    mt5.symbol_select(name, True)
    tf = {"1m": mt5.TIMEFRAME_M1, "5m": mt5.TIMEFRAME_M5, "15m": mt5.TIMEFRAME_M15, "30m": mt5.TIMEFRAME_M30,
          "1h": mt5.TIMEFRAME_H1, "4h": mt5.TIMEFRAME_H4, "1d": mt5.TIMEFRAME_D1}[timeframe]
    chunk = timedelta(days={"1m": 30, "5m": 120}.get(timeframe, 720))
    parts, cur = [], start
    while cur < end:
        stop = min(end + timedelta(days=1), cur + chunk)
        rates = mt5.copy_rates_range(name, tf, cur, stop)
        if rates is not None and len(rates):
            part = pd.DataFrame(rates)
            # a request older than the saved history can answer with a bar from another date
            parts.append(part[(part["time"] >= cur.timestamp()) & (part["time"] <= stop.timestamp())])
        cur = stop
    if not sum(map(len, parts)):
        raise DataError(f"MT5 has no {timeframe} bars for {name} in that period. Check Tools > Options > Charts > Max bars.")
    raw = pd.concat(parts).drop_duplicates("time")
    point = mt5.symbol_info(name).point
    if timeframe == "1d":
        idx = pd.DatetimeIndex(pd.to_datetime(raw["time"], unit="s")).tz_localize("UTC")
    else:
        idx = server_to_utc(raw["time"].to_numpy(), european_weeks(mt5, start, stop))
    df = pd.DataFrame({"open": raw["open"].to_numpy(), "high": raw["high"].to_numpy(), "low": raw["low"].to_numpy(),
                       "close": raw["close"].to_numpy(), "volume": raw["tick_volume"].to_numpy(dtype=float),
                       "spread": raw["spread"].to_numpy(dtype=float) * point}, index=idx)
    acc = mt5.account_info()
    return df, {"ticker": name, "server": acc.server if acc else None, "volume": "tick volume"}


# -------------------------------------------------------------------- store
class BarStore:
    def __init__(self, root: Path | None = None):
        self.root = Path(root or DATA_ROOT) / "bars"

    def _paths(self, source: str, symbol: str, timeframe: str) -> tuple[Path, Path]:
        base = self.root / source / symbol
        return base / f"{timeframe}.parquet", base / f"{timeframe}.json"

    def read(self, source: str, symbol: str, timeframe: str) -> tuple[pd.DataFrame | None, dict[str, Any]]:
        path, meta = self._paths(source, symbol, timeframe)
        if not path.exists():
            return None, {}
        return pd.read_parquet(path), json.loads(meta.read_text("utf-8")) if meta.exists() else {}

    def write(self, source: str, symbol: str, timeframe: str, df: pd.DataFrame, meta: dict[str, Any]) -> None:
        path, meta_path = self._paths(source, symbol, timeframe)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        df.to_parquet(tmp)
        tmp.replace(path)
        meta_path.write_text(json.dumps(meta, indent=1), "utf-8")

    def get(self, source: str, symbol: str, timeframe: str, start_day: int, end_day: int, *,
            refresh: bool = False) -> Bars:
        """Bars from start_day to end_day (trading days). Downloads whatever the saved copy does not cover."""
        if source not in SOURCES:
            raise DataError(f"unknown data source: {source}")
        if symbol not in MARKETS:
            raise DataError(f"unknown market: {symbol}")
        with _lock:
            df, meta = self.read(source, symbol, timeframe)
            today = iso_to_day(datetime.now(UTC).date().isoformat())
            want_end = min(end_day, today)
            asked = meta.get("requested", [])
            covered = df is not None and asked and asked[0] <= start_day and asked[1] >= want_end
            # a saved copy that ends today was still forming when it was downloaded
            stale = covered and want_end >= today and meta.get("fetched_at", "")[:13] != datetime.now(UTC).isoformat()[:13]
            if refresh or not covered or stale:
                lo = min(start_day, asked[0]) if asked else start_day
                hi = max(want_end, asked[1]) if asked else want_end
                start = datetime.fromisoformat(day_to_iso(lo)).replace(tzinfo=UTC) - timedelta(days=1)
                end = min(datetime.fromisoformat(day_to_iso(hi)).replace(tzinfo=UTC) + timedelta(days=2),
                          datetime.now(UTC) + timedelta(days=1))
                if source == "yahoo":
                    ticker = yahoo_symbol(symbol, timeframe)
                    new, extra = fetch_yahoo(ticker, timeframe, start, end), {"ticker": ticker}
                else:
                    new, extra = fetch_mt5(symbol, timeframe, start, end)
                new, dropped = clean(new)
                if df is not None and timeframe != "1d":
                    # intraday history that Yahoo no longer serves stays available from earlier downloads
                    df = pd.concat([df.tz_convert("UTC"), new.tz_convert("UTC")])
                    df = df[~df.index.duplicated(keep="last")].sort_index()
                else:
                    df = new
                meta = {**extra, "source": source, "requested": [lo, hi], "dropped_rows": dropped,
                        "fetched_at": datetime.now(UTC).isoformat(timespec="seconds")}
                self.write(source, symbol, timeframe, df, meta)
        bars = Bars.from_frame(symbol, timeframe, df, {k: meta.get(k) for k in ("source", "ticker", "server", "fetched_at",
                                                                               "dropped_rows", "volume") if meta.get(k) is not None})
        lo = int(np.searchsorted(bars.day, start_day, "left"))
        out = bars.slice(lo, len(bars)).until_day(end_day)
        if len(out) == 0:
            raise DataError(f"No {timeframe} bars for {MARKETS[symbol].name} between {day_to_iso(start_day)} and "
                            f"{day_to_iso(end_day)} from {SOURCES[source]}.")
        return out

    def catalog(self) -> list[dict[str, Any]]:
        out = []
        for meta_path in sorted(self.root.glob("*/*/*.json")):
            source, symbol, tf = meta_path.parts[-3], meta_path.parts[-2], meta_path.stem
            df, meta = self.read(source, symbol, tf)
            if df is not None and len(df):
                out.append({"source": source, "symbol": symbol, "timeframe": tf, "bars": len(df),
                            "first": df.index[0].isoformat(), "last": df.index[-1].isoformat(),
                            "ticker": meta.get("ticker"), "fetched_at": meta.get("fetched_at"),
                            "dropped_rows": meta.get("dropped_rows", 0)})
        return out


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Drop unusable rows and repair highs and lows that do not contain the open and close."""
    n = len(df)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    px = df[["open", "high", "low", "close"]]
    df = df[(px > 0).all(axis=1) & np.isfinite(px).all(axis=1)].copy()
    df["high"] = df[["open", "high", "low", "close"]].max(axis=1)
    df["low"] = df[["open", "high", "low", "close"]].min(axis=1)
    return df, n - len(df)


def quality(bars: Bars) -> dict[str, Any]:
    """Coverage summary shown on the report: missing weekdays, long gaps and suspicious jumps."""
    days = np.unique(bars.day)
    weekday = (days + 3) % 7  # 1970-01-01 was a Thursday; Monday is 0
    span = np.arange(days[0], days[-1] + 1)
    expected = span if MARKETS[bars.symbol].asset_class == "crypto" else span[(span + 3) % 7 < 5]
    missing = np.setdiff1d(expected, days)
    jumps = np.abs(bars.open[1:] / bars.close[:-1] - 1)
    limit = 0.15 if MARKETS[bars.symbol].asset_class == "crypto" else 0.08
    return {"symbol": bars.symbol, "timeframe": bars.timeframe, "bars": len(bars), "first_day": day_to_iso(days[0]),
            "last_day": day_to_iso(days[-1]), "missing_days": len(missing),
            "missing_pct": round(100 * len(missing) / max(1, len(expected)), 2),
            "weekend_days": int((weekday >= 5).sum()), "jumps": int((jumps > limit).sum()),
            "note": MARKETS[bars.symbol].note if bars.provenance.get("source") == "yahoo" else "", **bars.provenance}


__all__ = ["MARKETS", "SOURCES", "TF_MINUTES", "YAHOO_LIMITS", "BarStore", "DataError", "mt5_status", "quality"]
