"""Report downloads: a self-contained HTML page, an Excel workbook and a CSV of trades."""

from __future__ import annotations

import csv
import io
from html import escape
from typing import Any

import numpy as np
import pandas as pd

from .bars import day_to_iso
from .data import MARKETS

TRADE_COLUMNS = (("id", "Trade"), ("market", "Market"), ("direction", "Direction"), ("setup", "Setup"), ("lots", "Lots"), ("entered", "Entered (New York)"),
                 ("entry_price", "Entry price"), ("stop", "First stop"), ("exited", "Exited (New York)"), ("exit_price", "Exit price"),
                 ("exit_reason", "Exit reason"), ("gross", "Price profit"), ("spread_cost", "Spread"), ("slippage_cost", "Slippage"),
                 ("commission", "Commission"), ("swap", "Swap"), ("net", "Net profit"), ("r", "R"))


def _time(ns: int, daily: bool) -> str:
    t = pd.Timestamp(ns, tz="UTC")
    return t.strftime("%Y-%m-%d") if daily else t.tz_convert("America/New_York").strftime("%Y-%m-%d %H:%M")


def trade_table(report: dict[str, Any]) -> list[dict[str, Any]]:
    daily = report["config"]["timeframe"] == "1d"
    return [{"setup": "", **t, "market": MARKETS[t["symbol"]].name, "direction": "Long" if t["side"] > 0 else "Short",
             "entered": _time(t["entry_ts"], daily), "exited": _time(t["exit_ts"], daily),
             "exit_reason": t["exit_reason"].replace("_", " ")} for t in report["trades"]]


def to_csv(report: dict[str, Any]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([label for _, label in TRADE_COLUMNS])
    for t in trade_table(report):
        w.writerow([round(t[k], 6) if isinstance(t[k], float) else t[k] for k, _ in TRADE_COLUMNS])
    return buf.getvalue()


SUMMARY = (("Starting capital", "capital", "money"), ("Final equity", "final_equity", "money"), ("Net profit", "net_profit", "money"),
           ("Annual return", "cagr_pct", "pct"), ("Maximum drawdown (daily close)", "max_drawdown_pct", "pct"),
           ("Maximum drawdown (intraday)", "max_intraday_drawdown_pct", "pct"), ("Longest time below a peak", "max_drawdown_days", "days"),
           ("Profit factor", "profit_factor", "num"), ("Sharpe ratio", "sharpe", "num"), ("Sortino ratio", "sortino", "num"),
           ("Trades", "trades", "int"), ("Win rate", "win_rate_pct", "pct"), ("Average result per trade", "expectancy_r", "r"),
           ("Average win", "avg_win", "money"), ("Average loss", "avg_loss", "money"), ("Longest losing streak", "longest_losing_streak", "int"),
           ("Time in the market", "exposure_pct", "pct"), ("Spread paid", "spread", "money"), ("Slippage", "slippage", "money"),
           ("Commission", "commission", "money"), ("Overnight financing", "swap", "money"))


def fmt(v: Any, kind: str) -> str:
    if v is None:
        return "–"
    return {"money": lambda: f"{v:,.2f}", "pct": lambda: f"{v:.1f}%", "num": lambda: f"{v:.2f}", "int": lambda: f"{int(v):,}",
            "days": lambda: f"{int(v):,} days", "r": lambda: f"{v:+.2f}R"}[kind]()


def to_xlsx(report: dict[str, Any], mc: dict | None, wf: dict | None) -> bytes:
    import xlsxwriter

    buf = io.BytesIO()
    # text from the user or a preset must never be read as a formula
    wb = xlsxwriter.Workbook(buf, {"in_memory": True, "strings_to_formulas": False, "strings_to_urls": False, "nan_inf_to_errors": True})
    bold, money, head = wb.add_format({"bold": True}), wb.add_format({"num_format": "#,##0.00"}), wb.add_format({"bold": True, "bg_color": "#EFE6D8"})

    def sheet(name: str, header: list[str], rows: list[list[Any]], widths: list[int] | None = None):
        ws = wb.add_worksheet(name)
        ws.write_row(0, 0, header, head)
        for i, row in enumerate(rows, 1):
            for j, v in enumerate(row):
                if v is not None:
                    ws.write(i, j, v, money if isinstance(v, float) else None)
        ws.freeze_panes(1, 0)
        for j, width in enumerate(widths or [16] * len(header)):
            ws.set_column(j, j, width)
        return ws

    s, cfg = report["summary"], report["config"]
    ws = wb.add_worksheet("Summary")
    ws.set_column(0, 0, 34)
    ws.set_column(1, 1, 60)
    ws.write(0, 0, report["name"], bold)
    rows = [("Strategy", report["strategy"]["name"]), ("Period", f"{cfg['start']} to {cfg['end']}"), ("Bars", f"{cfg['timeframe']} from {report['source_name']}"),
            ("Markets", ", ".join(MARKETS[m].name for m in cfg["markets"])), ("Broker costs", report["broker_name"])]
    rows += [(label, fmt(s.get(key), kind)) for label, key, kind in SUMMARY]
    rows += [(f"Setting: {p['label']}", str(cfg["params"][p["key"]])) for p in report["strategy"]["params"]]
    rows += [("Note", w["text"]) for w in report["warnings"]]
    for i, (a, b) in enumerate(rows, 2):
        ws.write(i, 0, a)
        ws.write(i, 1, b)
    sheet("Trades", [x for _, x in TRADE_COLUMNS], [[t[k] for k, _ in TRADE_COLUMNS] for t in trade_table(report)])
    eq = report["equity"]
    n = len(eq["day"])
    ws = sheet("Equity", ["Day", "Equity", "Lowest equity", "Balance", "Open positions", "Buy and hold"],
               [[day_to_iso(eq["day"][i]), float(eq["equity"][i]), float(eq["low"][i]), float(eq["balance"][i]), eq["open_positions"][i],
                 float(report["benchmark"][i])] for i in range(n)])
    chart = wb.add_chart({"type": "line"})
    for col, name in ((1, "Equity"), (5, "Buy and hold")):
        chart.add_series({"name": name, "categories": ["Equity", 1, 0, n, 0], "values": ["Equity", 1, col, n, col], "line": {"width": 1.25}})
    chart.set_size({"width": 860, "height": 380})
    ws.insert_chart("H2", chart)
    sheet("By year", ["Year", "Return %", "Max drawdown %"], [[y["year"], y["return_pct"], y["max_drawdown_pct"]] for y in s["yearly"]])
    sheet("By market", ["Market", "Trades", "Win rate %", "Net profit", "Profit factor", "Average R", "Swap", "Average days held"],
          [[MARKETS[g["market"]].name, g["trades"], g["win_rate_pct"], g["net_profit"], g["profit_factor"], g["expectancy_r"], g["swap"], g["avg_days_held"]]
           for g in s["by_market"]])
    if mc:
        rows = [[f"{p}th percentile", mc["final_equity"][f"p{p}"], mc["max_drawdown_pct"][f"p{p}"]] for p in (5, 25, 50, 75, 95)]
        rows += [["Simulations", mc["runs"]], ["Chance of a loss %", mc["prob_loss_pct"]],
                 [f"Chance of a drawdown over {mc['dd_limit_pct']:g}% (%)", mc["prob_dd_over_limit_pct"]]]
        sheet("Monte Carlo", ["Measure", "Final equity", "Max drawdown %"], rows, [40, 18, 18])
    if wf:
        sheet("Walk-forward", ["Fold", "Tuned on", "Unseen period", *wf["tuned"], "Tuning return %", "Unseen return %", "Unseen drawdown %", "Unseen trades",
                               "Original settings, unseen return %"],
              [[f["fold"], f"{f['in_start']} to {f['in_end']}", f"{f['out_start']} to {f['out_end']}", *[f["chosen"][k] for k in wf["tuned"]],
                f["in"]["return_pct"], f["out"]["return_pct"], f["out"]["max_drawdown_pct"], f["out"]["trades"], f["base_out"]["return_pct"]]
               for f in wf["folds"]], [6, 26, 26, *[14] * len(wf["tuned"]), 18, 18, 18, 14, 30])
    wb.close()
    return buf.getvalue()


# -------------------------------------------------------------------- HTML
def _svg(series: list[tuple[str, str, list[float]]], days: list[int], *, height: int = 260, log: bool = False, zero: bool = False) -> str:
    w, pad = 1000, 64
    arrays = [np.asarray(v, dtype=float) for _, _, v in series]
    if log:
        arrays = [np.log10(np.maximum(a, 1e-6)) for a in arrays]
    lo, hi = min(a.min() for a in arrays), max(a.max() for a in arrays)
    if zero:
        hi = max(hi, 0.0)
    hi = hi if hi > lo else lo + 1
    n = len(days)
    keep = np.unique(np.linspace(0, n - 1, min(n, 1200)).astype(int))
    x = pad + (w - pad - 10) * keep / max(1, n - 1)
    y = lambda v: 10 + (height - 40) * (hi - v) / (hi - lo)  # noqa: E731
    parts = []
    for g in np.linspace(lo, hi, 5):
        label = 10 ** g if log else g
        parts.append(f'<line x1="{pad}" x2="{w - 10}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="#eadfce"/>'
                     f'<text x="{pad - 8}" y="{y(g) + 4:.1f}" text-anchor="end">{label:,.0f}</text>')
    for i in np.linspace(0, n - 1, 7).astype(int):
        parts.append(f'<text x="{pad + (w - pad - 10) * i / max(1, n - 1):.0f}" y="{height - 8}" text-anchor="middle">{day_to_iso(days[i])[:7]}</text>')
    for (_, color, _), a in zip(series, arrays, strict=True):
        pts = " ".join(f"{px:.1f},{y(v):.1f}" for px, v in zip(x, a[keep], strict=True))
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.6"/>')
    legend = " ".join(f'<span><i style="background:{c}"></i>{escape(name)}</span>' for name, c, _ in series)
    return f'<div class="legend">{legend}</div><svg viewBox="0 0 {w} {height}" role="img">{"".join(parts)}</svg>'


def _table(header: list[str], rows: list[list[str]]) -> str:
    return ("<table><thead><tr>" + "".join(f"<th>{escape(h)}</th>" for h in header) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{'–' if c is None else escape(str(c))}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")


CSS = """body{font:15px/1.5 'Segoe UI',system-ui,sans-serif;background:#f4efe6;color:#1d1a16;margin:0}main{max-width:1080px;margin:24px auto;background:#fffdf8;
border:1px solid #e4d9c8;border-radius:16px;padding:32px}h1{font:600 30px Georgia,serif;margin:0 0 6px}h2{font-size:19px;margin:30px 0 8px}
.meta{color:#6d6458}table{width:100%;border-collapse:collapse;font-size:13px}th,td{border-bottom:1px solid #eadfce;text-align:left;padding:6px 8px}
th{color:#6d6458}svg{width:100%}svg text{font-size:12px;fill:#6d6458}.legend span{margin-right:16px;font-size:13px}.legend i{display:inline-block;width:12px;
height:3px;margin-right:6px;vertical-align:middle}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.grid div{background:#f7f1e7;border-radius:10px;
padding:12px}.grid strong{display:block;font-size:20px}.grid span{color:#6d6458;font-size:12px}@media print{body{background:#fff}main{border:0;margin:0}}"""


def to_html(report: dict[str, Any], mc: dict | None, wf: dict | None) -> str:
    s, cfg, eq = report["summary"], report["config"], report["equity"]
    e = np.asarray(eq["equity"], dtype=float)
    dd = -(1 - e / np.maximum.accumulate(np.maximum(e, cfg["capital"]))) * 100
    log = bool(e.min() > 0 and e.max() / e.min() > 8)
    parts = [f"<h1>{escape(report['name'])}</h1><p class='meta'>{escape(report['strategy']['name'])} · {cfg['start']} to {cfg['end']} · "
             f"{'daily' if cfg['timeframe'] == '1d' else cfg['timeframe']} bars from {escape(report['source_name'])} · {escape(report['broker_name'])} costs</p>",
             "<div class='grid'>" + "".join(f"<div><strong>{fmt(s.get(k), kind)}</strong><span>{escape(label)}</span></div>"
                                            for label, k, kind in SUMMARY[:12]) + "</div>"]
    if report["warnings"]:
        parts.append("<h2>Read before trusting the numbers</h2><ul>" + "".join(f"<li>{escape(w['text'])}</li>" for w in report["warnings"]) + "</ul>")
    parts.append(f"<h2>Equity{' (log scale)' if log else ''}</h2>" + _svg([("Strategy", "#1f5f4a", eq["equity"]), ("Buy and hold", "#b08d57", report["benchmark"])],
                                                                        eq["day"], log=log))
    parts.append("<h2>Drawdown, %</h2>" + _svg([("Drawdown", "#a4452c", dd.tolist())], eq["day"], height=180, zero=True))
    parts.append("<h2>By year</h2>" + _table(["Year", "Return", "Maximum drawdown"], [[y["year"], fmt(y["return_pct"], "pct"), fmt(y["max_drawdown_pct"], "pct")] for y in s["yearly"]]))
    parts.append("<h2>By market</h2>" + _table(["Market", "Trades", "Win rate", "Net profit", "Profit factor", "Average R"],
                 [[MARKETS[g["market"]].name, g["trades"], fmt(g["win_rate_pct"], "pct"), fmt(g["net_profit"], "money"), fmt(g["profit_factor"], "num"), fmt(g["expectancy_r"], "r")] for g in s["by_market"]]))
    if "prop" in report:
        p, firm = report["prop"], report["prop"]["firm"]
        c, roll = p["check"], p["rolling"]
        title = f"{firm['firm']}, {firm['program']}" if firm else "Custom rules"
        parts.append(f"<h2>Prop-firm check: {escape(title)}</h2><p>From the first day: <strong>{c['result']}</strong>"
                     + (f" ({escape(c.get('reason') or '')} on {c['day']})" if c.get("reason") else f" on {c['day']}" if c["day"] else "")
                     + f". Started every month: {roll['passed']} passed, {roll['failed']} failed, {roll['open']} undecided.</p>")
    if mc:
        parts.append(f"<h2>Monte Carlo, {mc['runs']:,} simulations</h2>" + _table(["Percentile", "Final equity", "Maximum drawdown"],
                     [[f"{q}th", fmt(mc["final_equity"][f"p{q}"], "money"), fmt(mc["max_drawdown_pct"][f"p{q}"], "pct")] for q in (5, 25, 50, 75, 95)])
                     + f"<p>Chance of a loss: {mc['prob_loss_pct']:.1f}%. Chance of a drawdown over {mc['dd_limit_pct']:g}%: {mc['prob_dd_over_limit_pct']:.1f}%.</p>")
    if wf:
        w = wf["summary"]
        parts.append("<h2>Walk-forward, unseen periods only</h2>" + _table(["", "Annual return", "Maximum drawdown", "Profit factor", "Trades"],
                     [[name, fmt(w[k]["cagr_pct"], "pct"), fmt(w[k]["max_drawdown_pct"], "pct"), fmt(w[k]["profit_factor"], "num"), w[k]["trades"]]
                      for name, k in (("Tuned settings", "tuned"), ("Original settings", "fixed"))]))
    parts.append("<h2>Settings</h2>" + _table(["Setting", "Value"], [[p["label"], cfg["params"][p["key"]]] for p in report["strategy"]["params"]]))
    parts.append("<h2>Costs used</h2>" + _table(["Market", "Contract", "Spread", "Slippage", "Commission per side", "Swap long, % a year", "Minimum lot"],
                 [[MARKETS[k].name, i["contract_size"], i["spread"], i["slippage"], i["commission_per_lot_side"], i["swap_long_pct"], i["min_lot"]] for k, i in report["instruments"].items()]))
    keep = ("id", "market", "direction", "lots", "entered", "entry_price", "exited", "exit_price", "exit_reason", "net", "r")
    labels = dict(TRADE_COLUMNS)
    parts.append("<h2>Trades</h2>" + _table([labels[k] for k in keep],
                 [[f"{t[k]:,.2f}" if isinstance(t[k], float) else t[k] for k in keep] for t in trade_table(report)]))
    parts.append("<p class='meta'>A backtest of a public video’s rules, for study. Past or simulated results do not predict future returns.</p>")
    return f"<!doctype html><html lang='en'><meta charset='utf-8'><title>{escape(report['name'])}</title><style>{CSS}</style><main>{''.join(parts)}</main></html>"
