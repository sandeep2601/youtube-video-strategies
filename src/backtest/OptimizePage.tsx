import { useMemo, useState } from 'react'
import { EngineOffline, api, type Optimization, type OptimizeResult, type OptimizeRow, type Param, type Report } from './api'
import { EquityChart } from './charts'
import { int, num, pct, tone } from './format'
import { useJob, useLoad } from './hooks'
import { JobProgress, Notice, OfflineNotice, Stat } from './ui'

const MAX_COMBINATIONS = 1000

const METRICS = [
  { key: 'sharpe', label: 'Sharpe ratio', show: (v: number | null) => num(v), low: false },
  { key: 'cagr_pct', label: 'Annual return', show: (v: number | null) => pct(v), low: false },
  { key: 'calmar', label: 'Return ÷ drawdown', show: (v: number | null) => num(v), low: false },
  { key: 'profit_factor', label: 'Profit factor', show: (v: number | null) => num(v), low: false },
  { key: 'max_drawdown_pct', label: 'Maximum drawdown', show: (v: number | null) => pct(v), low: true },
  { key: 'trades', label: 'Trades', show: (v: number | null) => int(v), low: false },
] as const
type MetricKey = (typeof METRICS)[number]['key']

const same = (a: Record<string, number>, b: Record<string, number>) => Object.keys(a).every((k) => a[k] === b[k])
const round = (v: number) => Math.round(v * 1e6) / 1e6

export default function OptimizePage({ id }: { id?: string }) {
  const runs = useLoad(api.runs, 'runs')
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
        <h2>Run a backtest first</h2>
        <p>Optimizing starts from a saved report, so it uses the same data and costs.</p>
        <a className="primary" href="#/backtest">
          Run a backtest
        </a>
      </section>
    )
  }
  return (
    <article className="panel">
      <header className="report-header">
        <p className="eyebrow">Optimize</p>
        <h2>Find settings, then test them on hidden data</h2>
        <p className="lede">
          Every setting is tried on the first part of a saved report. The last months stay hidden until you open them, so
          you can check your choice on data it was not picked from.
        </p>
      </header>
      <div className="fields controls">
        <label className="field wide">
          <span>Saved report</span>
          <select value={id ?? ''} onChange={(e) => (window.location.hash = `#/optimize/${e.target.value}`)}>
            <option value="" disabled>
              Choose a report
            </option>
            {runs.data.map((r) => (
              <option key={r.id} value={r.id}>
                {r.name} ({r.config.start} to {r.config.end})
              </option>
            ))}
          </select>
        </label>
      </div>
      {id && <Loader key={id} id={id} />}
    </article>
  )
}

function Loader({ id }: { id: string }) {
  const report = useLoad(() => api.run(id), id)
  const search = useLoad(() => api.optimization(id), id)
  const problem = report.error ?? search.error
  if (problem) return <Notice level="high">{problem.message}</Notice>
  if (!report.data || !search.data) return <p className="loading">Loading the report…</p>
  return <Workspace report={report.data} search={search.data} onChange={search.reload} />
}

type Range = { on: boolean; from: string; to: string; step: string }

function firstRange(p: Param, used?: number[]): Range {
  const grid = used && used.length > 1 ? used : (p.grid as number[])
  if (grid.length > 1) {
    const step = round(grid[1] - grid[0])
    const to = round(grid[0] + Math.floor((grid[grid.length - 1] - grid[0]) / step + 1e-9) * step)
    return { on: true, from: String(grid[0]), to: String(to), step: String(step) }
  }
  // not tuned by default: offer half, the same and one and a half times the usual value
  const half = p.type === 'int' ? Math.max(1, Math.round(Number(p.default) / 2)) : round(Number(p.default) / 2)
  return { on: false, from: String(half), to: String(round(half * 3)), step: String(half) }
}

function expand(r: Range): number[] | null {
  const [from, to, step] = [r.from, r.to, r.step].map((v) => (v.trim() === '' ? Number.NaN : Number(v)))
  if (![from, to, step].every(Number.isFinite) || to < from || step <= 0) return null
  const n = Math.floor((to - from) / step + 1e-9) + 1
  return n > MAX_COMBINATIONS ? null : Array.from({ length: n }, (_, i) => round(from + i * step))
}

function Workspace({ report, search, onChange }: { report: Report; search: Optimization; onChange: () => void }) {
  const tunable = report.strategy.params.filter((p) => p.type === 'int' || p.type === 'float')
  const { result } = search
  const [ranges, setRanges] = useState<Record<string, Range>>(() =>
    Object.fromEntries(
      tunable.map((p) => {
        const range = firstRange(p, result?.axes[p.key])
        return [p.key, result ? { ...range, on: p.key in result.axes } : range]
      }),
    ),
  )
  const [objective, setObjective] = useState<string>(result?.objective ?? 'sharpe')
  const [hidden, setHidden] = useState(result ? String(result.hidden_months) : '')
  const { job, error, start, cancel } = useJob(onChange)

  const chosen = tunable.filter((p) => ranges[p.key].on).map((p) => [p.key, expand(ranges[p.key])] as const)
  const bad = chosen.some(([, v]) => v === null)
  const count = chosen.length ? chosen.reduce((n, [, v]) => n * (v?.length ?? 0), 1) : 0
  const edit = (key: string, change: Partial<Range>) =>
    setRanges((all) => ({ ...all, [key]: { ...all[key], ...change } }))

  return (
    <>
      <form
        onSubmit={(e) => {
          e.preventDefault()
          void start(() =>
            api.optimize(report.id, {
              grid: Object.fromEntries(chosen),
              objective,
              hidden_months: hidden ? Number(hidden) : null,
            }),
          )
        }}
      >
        <h3>Ranges to try</h3>
        <div className="table-scroll">
          <table className="ranges">
            <thead>
              <tr>
                <th>Setting</th>
                <th>In the report</th>
                <th>From</th>
                <th>To</th>
                <th>Step</th>
                <th>Values</th>
              </tr>
            </thead>
            <tbody>
              {tunable.map((p) => {
                const r = ranges[p.key]
                const values = expand(r)
                return (
                  <tr key={p.key}>
                    <td>
                      <label className="check">
                        <input type="checkbox" checked={r.on} onChange={(e) => edit(p.key, { on: e.target.checked })} />
                        {p.label}
                      </label>
                    </td>
                    <td>{String(report.config.params[p.key])}</td>
                    {(['from', 'to', 'step'] as const).map((part) => (
                      <td key={part}>
                        <input
                          type="number"
                          step="any"
                          required={r.on}
                          disabled={!r.on}
                          aria-label={`${p.label}, ${part}`}
                          value={r[part]}
                          onChange={(e) => edit(p.key, { [part]: e.target.value })}
                        />
                      </td>
                    ))}
                    <td>{!r.on ? 'Not changed' : values ? shorten(values) : 'Check this range'}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
        <div className="fields controls">
          <label className="field">
            <span>Pick settings by</span>
            <select value={objective} onChange={(e) => setObjective(e.target.value)}>
              {METRICS.slice(0, 4).map((m) => (
                <option key={m.key} value={m.key}>
                  {m.label}
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            <span>Months to hide at the end</span>
            <input type="number" min={1} max={120} placeholder="Automatic: last fifth" value={hidden} onChange={(e) => setHidden(e.target.value)} />
          </label>
          {job ? (
            <JobProgress job={job} onCancel={cancel} />
          ) : (
            <button className="primary" type="submit" disabled={bad || count < 2 || count > MAX_COMBINATIONS}>
              Try {int(count)} combinations
            </button>
          )}
        </div>
        {count > MAX_COMBINATIONS && (
          <Notice level="medium">The limit is {int(MAX_COMBINATIONS)} combinations. Use larger steps or fewer settings.</Notice>
        )}
        {error && <Notice level="high">{error}</Notice>}
      </form>
      {result && !job && <Result key={JSON.stringify([result.axes, result.objective, result.hidden_start])} report={report} search={search} result={result} onChange={onChange} />}
    </>
  )
}

const shorten = (v: number[]) => (v.length <= 6 ? v.join(', ') : `${v.slice(0, 3).join(', ')} … ${v[v.length - 1]} (${v.length})`)

function Result({
  report,
  search,
  result,
  onChange,
}: {
  report: Report
  search: Optimization
  result: OptimizeResult
  onChange: () => void
}) {
  const label = (key: string) => report.strategy.params.find((p) => p.key === key)?.label ?? key
  const describe = (params: Record<string, number>) =>
    Object.entries(params).map(([k, v]) => `${label(k)}: ${v}`).join(', ')
  const [selected, setSelected] = useState(result.best ?? result.rows[0].params)
  const [metric, setMetric] = useState<MetricKey>(result.objective)
  const row = result.rows.find((r) => same(r.params, selected)) ?? result.rows[0]
  const objective = METRICS.find((m) => m.key === result.objective)!
  const ranked = useMemo(
    () =>
      result.rows
        .filter((r) => r.trades >= result.min_trades && r[result.objective] != null)
        .sort((a, b) => (b[result.objective] ?? 0) - (a[result.objective] ?? 0)),
    [result],
  )
  const topSharpe = ranked.length ? Math.max(...ranked.map((r) => r.sharpe ?? -Infinity)) : null
  const lucky = topSharpe != null && result.luck_sharpe != null && topSharpe <= result.luck_sharpe
  const query = Object.entries(selected).map(([k, v]) => `${k}:${v}`).join(',')

  return (
    <section className="section">
      <h3>
        Search period: {result.search_start} to {result.search_end}
      </h3>
      <div className="stat-grid four">
        <Stat label="Combinations in this search" value={int(result.combinations)} />
        <Stat label="Different settings ever tried on this report" value={int(search.tried)} />
        <Stat label="Best Sharpe ratio found" value={num(topSharpe)} />
        <Stat label="Best Sharpe ratio luck alone would give" value={num(result.luck_sharpe)} />
      </div>
      {lucky && (
        <Notice level="high">
          The best result is no better than luck would produce from {int(search.tried)} tries. Treat it as noise.
        </Notice>
      )}
      <p className="hint">
        The more settings you try, the better the best one looks by chance. The luck figure assumes settings with no edge
        that are unrelated to each other; similar settings make the real figure somewhat lower.
      </p>
      {ranked.length === 0 && (
        <Notice level="high">
          No combination made {result.min_trades} trades in the search period, so none can be ranked. Use a longer report or hide fewer months.
        </Notice>
      )}

      <HeatMap result={result} label={label} metric={metric} onMetric={setMetric} selected={selected} onSelect={setSelected} />

      <h3>Selected settings</h3>
      <p>{describe(selected)}</p>
      <Comparison
        rows={[
          ['Selected', row],
          ['Settings in the report', result.original],
        ]}
      />
      {row.trades < result.min_trades ? (
        <Notice level="medium">Only {row.trades} trades, too few to judge.</Notice>
      ) : (
        row.near != null &&
        row[result.objective] != null && (
          <p>
            {objective.label} here is {objective.show(row[result.objective])}; the settings one step away average{' '}
            {objective.show(row.near)}.{' '}
            {row.near < (row[result.objective] ?? 0) * 0.75
              ? 'The result drops quickly around this point, a common sign of luck.'
              : 'The neighbours do about as well, which is a good sign.'}
          </p>
        )
      )}
      <div className="actions">
        <a href={`#/backtest/${report.config.strategy}?from=${report.id}&set=${query}`}>Full backtest with these settings</a>
      </div>
      <p className="hint">A full backtest covers the whole report, including the hidden months. Open the hidden period below first.</p>

      <HiddenPeriod key={query} report={report} search={search} result={result} selected={selected} describe={describe} onChange={onChange} />

      <h3>Ten best combinations</h3>
      <div className="table-scroll">
        <table className="trades">
          <thead>
            <tr>
              <th>#</th>
              {Object.keys(result.axes).map((k) => (
                <th key={k} className="n">
                  {label(k)}
                </th>
              ))}
              <th className="n">{objective.label}</th>
              <th className="n">Neighbours</th>
              <th className="n">Return a year</th>
              <th className="n">Max drawdown</th>
              <th className="n">Trades</th>
            </tr>
          </thead>
          <tbody>
            {ranked.slice(0, 10).map((r, i) => (
              <tr key={query + JSON.stringify(r.params)} className={same(r.params, selected) ? 'selected' : ''}>
                <td>
                  <button type="button" className="sort" onClick={() => setSelected(r.params)} aria-label={`Select ${describe(r.params)}`}>
                    {i + 1}
                  </button>
                </td>
                {Object.values(r.params).map((v, j) => (
                  <td key={j} className="n">
                    {v}
                  </td>
                ))}
                <td className="n">{objective.show(r[result.objective])}</td>
                <td className="n">{objective.show(r.near ?? null)}</td>
                <td className={`n ${tone(r.cagr_pct)}`}>{pct(r.cagr_pct)}</td>
                <td className="n">{pct(r.max_drawdown_pct)}</td>
                <td className="n">{int(r.trades)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

function Comparison({ rows }: { rows: [string, OptimizeRow][] }) {
  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            <th />
            <th className="n">Return a year</th>
            <th className="n">Max drawdown</th>
            <th className="n">Profit factor</th>
            <th className="n">Sharpe</th>
            <th className="n">Trades</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(([name, r]) => (
            <tr key={name}>
              <th scope="row">{name}</th>
              <td className={`n ${tone(r.cagr_pct)}`}>{pct(r.cagr_pct)}</td>
              <td className="n">{pct(r.max_drawdown_pct)}</td>
              <td className="n">{num(r.profit_factor)}</td>
              <td className="n">{num(r.sharpe)}</td>
              <td className="n">{int(r.trades)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

/** Worst to best: soft red, cream, green. */
function shade(position: number): string {
  const stops = [
    [226, 168, 150],
    [250, 243, 226],
    [127, 184, 153],
  ]
  const [a, b, t] = position < 0.5 ? [stops[0], stops[1], position * 2] : [stops[1], stops[2], position * 2 - 1]
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(' ')})`
}

function HeatMap({
  result,
  label,
  metric,
  onMetric,
  selected,
  onSelect,
}: {
  result: OptimizeResult
  label: (key: string) => string
  metric: MetricKey
  onMetric: (key: MetricKey) => void
  selected: Record<string, number>
  onSelect: (params: Record<string, number>) => void
}) {
  const moving = Object.keys(result.axes).filter((k) => result.axes[k].length > 1)
  const [x, setX] = useState(moving[0])
  const [y, setY] = useState<string | undefined>(moving[1])
  const m = METRICS.find((item) => item.key === metric)!
  const rows = useMemo(() => new Map(result.rows.map((r) => [Object.values(r.params).join(), r])), [result])
  // one colour scale for the whole search, so changing the other settings does not repaint the same number
  const [low, high] = useMemo(() => {
    const values = result.rows
      .filter((r) => r.trades >= result.min_trades && r[metric] != null)
      .map((r) => r[metric] as number)
    return [Math.min(...values), Math.max(...values)]
  }, [result, metric])
  const place = (v: number) => {
    const p = high > low ? (v - low) / (high - low) : 0.5
    return m.low ? 1 - p : p
  }
  const swap = (axis: 'x' | 'y', key: string) => {
    if (axis === 'x') {
      if (key === y) setY(x)
      setX(key)
    } else {
      if (key === x && y) setX(y)
      setY(key)
    }
  }
  const others = moving.filter((k) => k !== x && k !== y)
  const cell = (xv: number, yv?: number) => {
    const params = { ...selected, [x]: xv, ...(y ? { [y]: yv! } : {}) }
    const r = rows.get(Object.keys(result.axes).map((k) => params[k]).join())
    if (!r) return <td key={xv} />
    const few = r.trades < result.min_trades
    const v = r[metric]
    const marks = [
      same(params, selected) && 'selected',
      same(params, result.original.params) && 'original',
      few && 'few',
    ].filter(Boolean)
    const name = `${label(x)} ${xv}${y ? `, ${label(y)} ${yv}` : ''}: ${m.label} ${m.show(v)}, ${r.trades} trades`
    return (
      <td key={xv}>
        <button
          type="button"
          className={marks.join(' ')}
          style={few || v == null ? undefined : { background: shade(place(v)) }}
          aria-pressed={marks.includes('selected')}
          aria-label={name}
          title={name}
          onClick={() => onSelect(params)}
        >
          {m.show(v)}
        </button>
      </td>
    )
  }
  return (
    <>
      <h3>Heat map</h3>
      <div className="fields controls">
        <label className="field">
          <span>Show</span>
          <select value={metric} onChange={(e) => onMetric(e.target.value as MetricKey)}>
            {METRICS.map((item) => (
              <option key={item.key} value={item.key}>
                {item.label}
              </option>
            ))}
          </select>
        </label>
        {y &&
          (['x', 'y'] as const).map((axis) => (
            <label key={axis} className="field">
              <span>{axis === 'x' ? 'Across' : 'Down'}</span>
              <select value={axis === 'x' ? x : y} onChange={(e) => swap(axis, e.target.value)}>
                {moving.map((k) => (
                  <option key={k} value={k}>
                    {label(k)}
                  </option>
                ))}
              </select>
            </label>
          ))}
        {others.map((k) => (
          <label key={k} className="field">
            <span>{label(k)}</span>
            <select value={selected[k]} onChange={(e) => onSelect({ ...selected, [k]: Number(e.target.value) })}>
              {result.axes[k].map((v) => (
                <option key={v} value={v}>
                  {v}
                </option>
              ))}
            </select>
          </label>
        ))}
      </div>
      <div className="table-scroll">
        <table className="heat">
          <thead>
            <tr>
              {y ? <td /> : <th>{label(x)}</th>}
              {result.axes[x].map((v) => (
                <th key={v} scope="col">
                  {v}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {(y ? result.axes[y] : [undefined]).map((yv) => (
              <tr key={yv ?? 'only'}>
                <th scope="row">{yv ?? m.label}</th>
                {result.axes[x].map((xv) => cell(xv, yv))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="hint">
        Green is better, red is worse. Solid outline: selected. Dashed outline: the settings in the report.
        {result.unranked > 0 && ` Grey: fewer than ${result.min_trades} trades, not ranked.`} Look for a broad green
        area rather than one bright cell.
      </p>
    </>
  )
}

function HiddenPeriod({
  report,
  search,
  result,
  selected,
  describe,
  onChange,
}: {
  report: Report
  search: Optimization
  result: OptimizeResult
  selected: Record<string, number>
  describe: (params: Record<string, number>) => string
  onChange: () => void
}) {
  const { job, error, start, cancel } = useJob(onChange)
  const shown = search.reveals.find((r) => r.hidden_start === result.hidden_start && sameKeys(r.params, selected))
  const looks = search.reveals.length
  const open = () => {
    const warning = looks
      ? 'You have already opened hidden data for this report. Another look is weaker evidence. Continue?'
      : 'Once you have seen the hidden period, it cannot test other settings fairly. Open it with the selected settings?'
    if (window.confirm(warning)) void start(() => api.reveal(report.id, selected))
  }
  return (
    <div className="hidden-box">
      <h3>
        Hidden period: {result.hidden_start} to {result.hidden_end}
      </h3>
      {shown ? (
        <>
          <p>{verdict(shown.chosen, shown.original, result)}</p>
          <Comparison
            rows={[
              ['Selected', shown.chosen],
              ['Settings in the report', shown.original],
            ]}
          />
          {shown.chosen.trades < result.min_trades && (
            <Notice level="medium">Only {shown.chosen.trades} trades in the hidden period, so this is a weak test.</Notice>
          )}
          <EquityChart
            curves={[
              { name: 'Selected', days: shown.chosen.curve.day, values: shown.chosen.curve.equity, color: '#1f5f4a' },
              { name: 'Settings in the report', days: shown.original.curve.day, values: shown.original.curve.equity, color: '#b08d57' },
            ]}
          />
          <p className="hint">
            Opened {new Date(shown.opened).toLocaleString()}, after {int(shown.tried_before)} different settings had been tried.
          </p>
        </>
      ) : (
        <>
          <p>
            {looks === 0
              ? 'Not opened yet. Settle on your settings first, then open it once.'
              : `Hidden data for this report was already opened ${looks === 1 ? 'once' : `${looks} times`}. Each further look makes the test weaker.`}
          </p>
          {job ? (
            <JobProgress job={job} onCancel={cancel} />
          ) : (
            <button className="primary" type="button" onClick={open}>
              Open it with the selected settings
            </button>
          )}
        </>
      )}
      {error && <Notice level="high">{error}</Notice>}
      {looks > 0 && (
        <>
          <h3>Every look so far</h3>
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Settings</th>
                  <th>Hidden from</th>
                  <th className="n">Return a year</th>
                  <th className="n">Report’s settings</th>
                </tr>
              </thead>
              <tbody>
                {search.reveals.map((r) => (
                  <tr key={r.opened + JSON.stringify(r.params)}>
                    <td>{describe(r.params)}</td>
                    <td>{r.hidden_start}</td>
                    <td className={`n ${tone(r.chosen.cagr_pct)}`}>{pct(r.chosen.cagr_pct)}</td>
                    <td className={`n ${tone(r.original.cagr_pct)}`}>{pct(r.original.cagr_pct)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  )
}

const sameKeys = (a: Record<string, number>, b: Record<string, number>) =>
  Object.keys(a).length === Object.keys(b).length && same(a, b)

function verdict(chosen: OptimizeRow, original: OptimizeRow, result: OptimizeResult): string {
  const key = result.objective
  const [a, b] = [chosen[key], original[key]]
  const name = key === 'sharpe' ? 'Sharpe ratio' : result.objective_label.toLowerCase()
  if (chosen.return_pct <= 0) return 'The selected settings lost money on data they had not seen.'
  if (a == null || b == null) return 'The selected settings made money on data they had not seen.'
  return a > b
    ? `The selected settings also did better on data they had not seen, going by ${name}.`
    : `The selected settings did not beat the report’s own on data they had not seen, going by ${name}.`
}
