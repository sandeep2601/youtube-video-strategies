"""Strategy interface. A strategy declares its own parameters, markets and timeframes; the dashboard builds its form
from that declaration, and the engine calls the hooks below."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, ClassVar

from ..bars import Bars, Days
from ..engine import Context
from ..fills import Fill


@dataclass(frozen=True)
class Param:
    key: str
    label: str
    type: str  # "int" | "float" | "choice" | "bool" | "time"
    default: Any
    help: str = ""
    min: float | None = None
    max: float | None = None
    step: float | None = None
    choices: tuple[tuple[str, str], ...] = ()  # (value, label)
    source: str = "video"  # "video": stated in the video; "assumption": needed to make the rule exact
    show_when: tuple[str, str] | None = None  # (other key, value)
    grid: tuple[Any, ...] = ()  # values walk-forward tries; empty means it is not tuned


class Strategy:
    slug: ClassVar[str]
    video_id: ClassVar[str]
    name: ClassVar[str]
    summary: ClassVar[str]
    params: ClassVar[tuple[Param, ...]]
    markets: ClassVar[tuple[str, ...]]  # default selection
    timeframes: ClassVar[tuple[str, ...]]
    default_timeframe: ClassVar[str]
    default_source: ClassVar[str] = "yahoo"
    default_years: ClassVar[float]
    range_note: ClassVar[str] = ""
    assumptions: ClassVar[tuple[str, ...]] = ()
    benchmark: ClassVar[dict[str, Any] | None] = None  # the video's published results

    def __init__(self, values: dict[str, Any] | None = None, timeframe: str | None = None):
        self.timeframe = timeframe or self.default_timeframe
        self.p = self.clean(values or {})
        self.check()

    @classmethod
    def clean(cls, values: dict[str, Any]) -> dict[str, Any]:
        known = {p.key: p for p in cls.params}
        unknown = set(values) - set(known)
        if unknown:
            raise ValueError(f"unknown setting: {', '.join(sorted(unknown))}")
        out: dict[str, Any] = {}
        for key, p in known.items():
            v = values.get(key, p.default)
            try:
                if p.type == "int":
                    if float(v) != int(float(v)):
                        raise ValueError
                    v = int(float(v))
                elif p.type == "float":
                    v = float(v)
                elif p.type == "bool":
                    v = v if isinstance(v, bool) else str(v).lower() == "true"
                elif p.type == "time":
                    h, m = str(v).split(":")
                    if not (0 <= int(h) < 24 and 0 <= int(m) < 60):
                        raise ValueError
                    v = f"{int(h):02d}:{int(m):02d}"
                elif p.type == "choice" and v not in [c[0] for c in p.choices]:
                    raise ValueError
            except (TypeError, ValueError):
                raise ValueError(f"{p.label}: {v!r} is not a valid value") from None
            if p.type in ("int", "float"):
                if (p.min is not None and v < p.min) or (p.max is not None and v > p.max):
                    raise ValueError(f"{p.label} must be between {p.min:g} and {p.max:g}")
            out[key] = v
        return out

    def check(self) -> None:
        """Raise ValueError when settings do not work together."""

    @classmethod
    def schema(cls) -> dict[str, Any]:
        return {"slug": cls.slug, "video_id": cls.video_id, "name": cls.name, "summary": cls.summary,
                "params": [asdict(p) for p in cls.params], "markets": list(cls.markets),
                "timeframes": list(cls.timeframes), "default_timeframe": cls.default_timeframe,
                "default_source": cls.default_source, "default_years": cls.default_years, "range_note": cls.range_note,
                "assumptions": list(cls.assumptions), "benchmark": cls.benchmark}

    # ---------------------------------------------------------------- hooks
    def warmup_days(self) -> int:
        """Completed trading days needed before the first signal."""
        return 0

    def notes(self, start: int, end: int) -> list[tuple[str, str]]:
        """(level, text) warnings about these settings and test days, shown on the report."""
        return []

    def start(self, ctx: Context, symbols: list[str]) -> None: ...

    def on_day(self, ctx: Context, symbol: str, day: int) -> None: ...

    def on_bar_open(self, ctx: Context, symbol: str) -> None: ...

    def on_bar_close(self, ctx: Context, symbol: str) -> None: ...

    def on_fill(self, ctx: Context, symbol: str, fill: Fill) -> None: ...

    def chart_lines(self, days: Days) -> list[dict[str, Any]]:
        """Levels for the trade chart: {"name", "color", "values"} with one value per trading day, as known when
        that day began."""
        return []

    def bar_lines(self, bars: Bars) -> list[dict[str, Any]]:
        """Levels that change during the day, with one value per bar. Drawn when a single trade is shown."""
        return []

    def trade_lines(self, bars: Bars, trade: dict[str, Any]) -> list[dict[str, Any]] | None:
        """Lines that belong to one trade, with one value per bar. `bars` holds the run's bars from the first one, so a
        line can start long before the trade. None means `bar_lines` is drawn instead."""
        return None


def minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)
