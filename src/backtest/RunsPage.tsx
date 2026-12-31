import { useState } from 'react'
import { EngineOffline, api, type Report, type RunCard } from './api'
import { EquityChart } from './charts'
import { COLORS, int, money, num, pct, tone } from './format'
import { useLoad } from './hooks'
import { Notice, OfflineNotice } from './ui'

const MAX_COMPARE = 4

export default function RunsPage() {
  const runs = useLoad(api.runs, 'runs')
  const [picked, setPicked] = useState<string[]>([])
  const [problem, setProblem] = useState<string | null>(null)

  if (runs.error) {
    return runs.error instanceof EngineOffline ? (
      <OfflineNotice onRetry={runs.reload} />
    ) : (
      <Notice level="high">{runs.error.message}</Notice>
    )
  }
  if (!runs.data) return <p className="loading">Loading…</p>
  if (runs.data.length === 0) {
    return (
      <section className="empty-state">
        <h2>No saved runs yet</h2>
        <p>Every backtest you run is saved here.</p>
        <a className="primary" href="#/backtest">
          Run the first backtest
        </a>
      </section>
    )
  }

  async function remove(run: RunCard) {
    if (!window.confirm(`Delete “${run.name}”? Its report cannot be recovered.`)) return
    try {
      await api.remove(run.id)
      setPicked((ids) => ids.filter((id) => id !== run.id))
      runs.reload()
    } catch (error) {
      setProblem((error as Error).message)
    }
  }

  return (
    <article className="panel">
      <header className="report-header">
        <p className="eyebrow">Saved runs</p>
        <h2>Backtest reports</h2>
        <p className="lede">Select two to four runs to compare them.</p>
      </header>
      {problem && <Notice level="high">{problem}</Notice>}
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th aria-label="Compare" />
              <th>Run</th>
              <th className="n">Return a year</th>
              <th className="n">Max drawdown</th>
              <th className="n">Profit factor</th>
              <th className="n">Sharpe</th>
              <th className="n">Trades</th>
              <th>Prop check</th>
              <th aria-label="Delete" />
            </tr>
          </thead>
          <tbody>
            {runs.data.map((run) => (
              <tr key={run.id}>
                <td>
                  <input
                    type="checkbox"
                    aria-label={`Compare ${run.name}`}
                    checked={picked.includes(run.id)}
                    disabled={!picked.includes(run.id) && picked.length >= MAX_COMPARE}
                    onChange={(e) =>
                      setPicked((ids) => (e.target.checked ? [...ids, run.id] : ids.filter((id) => id !== run.id)))
                    }
                  />
                </td>
                <td>
                  <a href={`#/runs/${run.id}`}>{run.name}</a>
                  <small className="sub">
                    {new Date(run.created).toLocaleString()} · {run.config.start} to {run.config.end} ·{' '}
                    {run.config.markets.length} market{run.config.markets.length === 1 ? '' : 's'} · {run.broker_name}
                  </small>
                </td>
                <td className={`n ${tone(run.card.cagr_pct ?? run.card.return_pct)}`}>
                  {run.card.cagr_pct == null ? `${pct(run.card.return_pct)} total` : pct(run.card.cagr_pct)}
                </td>
                <td className="n">{pct(run.card.max_drawdown_pct)}</td>
                <td className="n">{num(run.card.profit_factor)}</td>
                <td className="n">{num(run.card.sharpe)}</td>
                <td className="n">{int(run.card.trades)}</td>
                <td>{run.card.prop ? <span className={`tag ${run.card.prop}`}>{run.card.prop}</span> : '–'}</td>
                <td>
                  <button className="quiet" type="button" onClick={() => remove(run)} aria-label={`Delete ${run.name}`}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {picked.length >= 2 && <Compare ids={picked} />}
    </article>
  )
}

const ROWS: [string, (r: Report) => string][] = [
  ['Final equity', (r) => money(r.summary.final_equity)],
  ['Return a year', (r) => pct(r.summary.cagr_pct)],
  ['Maximum drawdown', (r) => pct(r.summary.max_drawdown_pct)],
  ['Profit factor', (r) => num(r.summary.profit_factor)],
  ['Sharpe ratio', (r) => num(r.summary.sharpe)],
  ['Trades', (r) => int(r.summary.trades)],
  ['Win rate', (r) => pct(r.summary.win_rate_pct)],
  ['Overnight financing', (r) => money(r.summary.swap)],
  ['Broker costs', (r) => r.broker_name],
  ['Bars', (r) => `${r.config.timeframe}, ${r.source_name}`],
]

function Compare({ ids }: { ids: string[] }) {
  const loaded = useLoad(() => Promise.all(ids.map(api.run)), ids.join())
  if (loaded.error) return <Notice level="high">{loaded.error.message}</Notice>
  if (!loaded.data) return <p className="loading">Loading the comparison…</p>
  const reports = loaded.data
  const settings = reports[0].strategy.params.filter(
    (p) => new Set(reports.map((r) => String(r.config.params[p.key]))).size > 1,
  )
  const growth = reports.flatMap((r) => r.equity.equity.map((v) => v / r.config.capital))
  const wide = growth.reduce((a, b) => Math.max(a, b)) > 8 * Math.max(0.001, growth.reduce((a, b) => Math.min(a, b)))
  return (
    <section className="section">
      <h3>Growth of $10,000{wide && ' (log scale)'}</h3>
      <EquityChart
        log={wide}
        curves={reports.map((r, i) => ({
          name: r.name,
          days: r.equity.day,
          values: r.equity.equity.map((v) => (v / r.config.capital) * 10_000),
          color: COLORS[i],
        }))}
      />
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th />
              {reports.map((r) => (
                <th key={r.id}>{r.name}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {ROWS.map(([label, show]) => (
              <tr key={label}>
                <th scope="row">{label}</th>
                {reports.map((r) => (
                  <td key={r.id}>{show(r)}</td>
                ))}
              </tr>
            ))}
            {settings.map((p) => (
              <tr key={p.key}>
                <th scope="row">{p.label}</th>
                {reports.map((r) => (
                  <td key={r.id}>{String(r.config.params[p.key]).replaceAll('_', ' ')}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
