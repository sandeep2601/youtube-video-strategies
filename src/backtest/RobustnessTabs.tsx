import { useState } from 'react'
import { api, type MonteCarlo, type Report, type WalkForward } from './api'
import { EquityChart, FanChart, HistogramChart } from './charts'
import { int, money, num, pct, tone } from './format'
import type { useJob } from './hooks'
import { JobProgress, Notice, Stat } from './ui'

const METHODS = {
  blocks: 'Stretches of days (keeps losing streaks)',
  trades: 'Random trades',
  shuffle: 'Same trades, new order',
} as const

export function MonteCarloTab({ report, onDone }: { report: Report; onDone: () => void }) {
  const [mc, setMc] = useState<MonteCarlo | null>(report.monte_carlo)
  const [method, setMethod] = useState<keyof typeof METHODS>('blocks')
  const [runs, setRuns] = useState('10000')
  const [limit, setLimit] = useState('30')
  const [extra, setExtra] = useState('0')
  const [skip, setSkip] = useState('0')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function run() {
    setBusy(true)
    setError(null)
    try {
      setMc(
        await api.monteCarlo(report.id, {
          method,
          runs: Number(runs),
          dd_limit_pct: Number(limit),
          extra_cost_pct: method === 'blocks' ? 0 : Number(extra),
          skip_pct: method === 'blocks' ? 0 : Number(skip),
        }),
      )
      onDone()
    } catch (problem) {
      setError((problem as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="section">
      <h3>How much of this result was the order of events?</h3>
      <p>
        Monte Carlo rebuilds the account thousands of times from pieces of this backtest. It shows how different the
        outcome could have been with the same strategy and different luck.
      </p>
      <form
        className="fields controls"
        onSubmit={(e) => {
          e.preventDefault()
          void run()
        }}
      >
        <label className="field wide">
          <span>Method</span>
          <select value={method} onChange={(e) => setMethod(e.target.value as keyof typeof METHODS)}>
            {Object.entries(METHODS).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          <span>Simulations</span>
          <select value={runs} onChange={(e) => setRuns(e.target.value)}>
            <option value="1000">1,000</option>
            <option value="10000">10,000</option>
            <option value="50000">50,000</option>
          </select>
        </label>
        <label className="field">
          <span>Drawdown I could not accept (%)</span>
          <input type="number" min={1} max={99} required value={limit} onChange={(e) => setLimit(e.target.value)} />
        </label>
        {method !== 'blocks' && (
          <>
            <label className="field">
              <span>Costs up to this much higher (%)</span>
              <input type="number" min={0} max={500} required value={extra} onChange={(e) => setExtra(e.target.value)} />
            </label>
            <label className="field">
              <span>Trades missed at random (%)</span>
              <input type="number" min={0} max={90} required value={skip} onChange={(e) => setSkip(e.target.value)} />
            </label>
          </>
        )}
        <button className="primary" type="submit" disabled={busy}>
          {busy ? 'Simulating…' : mc ? 'Run again' : 'Run Monte Carlo'}
        </button>
      </form>
      {error && <Notice level="high">{error}</Notice>}
      {mc && (
        <MonteCarloResult
          mc={mc}
          capital={report.config.capital}
          trades={report.trades.length}
          openLossRule={report.prop?.rules.floating_loss_pct != null}
        />
      )}
    </section>
  )
}

export function MonteCarloResult({
  mc,
  capital,
  trades,
  openLossRule,
}: {
  mc: MonteCarlo
  capital: number
  trades: number
  openLossRule: boolean
}) {
  return (
    <>
      <div className="stat-grid four">
        <Stat label="Chance of losing money" value={pct(mc.prob_loss_pct)} />
        <Stat label={`Chance of a drawdown over ${mc.dd_limit_pct}%`} value={pct(mc.prob_dd_over_limit_pct)} />
        <Stat label="Chance of losing half from a peak" value={pct(mc.prob_halved_pct)} />
        {mc.prop ? (
          <Stat label="Chance of passing the challenge" value={pct(mc.prop.pass_pct, 0)} />
        ) : (
          <Stat label="Middle result" value={money(mc.final_equity.p50)} />
        )}
      </div>
      <h3>
        Range of outcomes, {int(mc.runs)} simulations of {int(mc.sample_size)} {mc.fan.unit}s
      </h3>
      <FanChart mc={mc} capital={capital} />
      <div className="two">
        <div>
          <h3>Final equity</h3>
          {mc.final_hist.counts.length > 1 ? (
            <HistogramChart hist={mc.final_hist} actual={mc.actual.final_equity} kind="money" />
          ) : (
            <p>Changing only the order never changes the end result. Look at the drawdown instead.</p>
          )}
        </div>
        <div>
          <h3>Maximum drawdown</h3>
          <HistogramChart hist={mc.dd_hist} actual={mc.actual.max_drawdown_pct} kind="pct" />
        </div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Outcome</th>
            <th className="n">Final equity</th>
            <th className="n">Maximum drawdown</th>
          </tr>
        </thead>
        <tbody>
          {(
            [
              ['Worst 5% or lower', 'p5', 'p95'],
              ['Lower quarter', 'p25', 'p75'],
              ['Middle', 'p50', 'p50'],
              ['Upper quarter', 'p75', 'p25'],
              ['Best 5% or higher', 'p95', 'p5'],
            ] as const
          ).map(([label, equity, dd]) => (
            <tr key={label}>
              <td>{label}</td>
              <td className="n">{money(mc.final_equity[equity])}</td>
              <td className="n">{pct(mc.max_drawdown_pct[dd])}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="hint">
        More simulations make these percentages steadier, but they all reuse the same {int(trades)} trades.
        If the market changes in a way this period never saw, the real range is wider.
        {mc.method !== 'blocks' && ' Trades are placed one after another here, so overlapping positions are not captured.'}
        {openLossRule &&
          ' There are no challenge odds here, because simulated paths cannot show open losses. The Prop firm tab checks them.'}
        {mc.prop && ' The challenge odds use end-of-day equity, so real failure odds are higher.'}
      </p>
    </>
  )
}

const OBJECTIVES = [
  ['sharpe', 'Sharpe ratio'],
  ['calmar', 'Return ÷ drawdown'],
  ['cagr_pct', 'Annual return'],
  ['profit_factor', 'Profit factor'],
]

export function WalkForwardTab({ report, run }: { report: Report; run: ReturnType<typeof useJob> }) {
  const tunable = report.strategy.params.filter((p) => p.grid.length > 0)
  const [objective, setObjective] = useState('sharpe')
  const [inMonths, setInMonths] = useState('')
  const [outMonths, setOutMonths] = useState('')
  const [anchored, setAnchored] = useState(false)
  const [grid, setGrid] = useState<Record<string, string>>(() =>
    Object.fromEntries(tunable.map((p) => [p.key, p.grid.join(', ')])),
  )
  const { job, error, start, cancel } = run
  const values = Object.fromEntries(
    Object.entries(grid).map(([k, v]) => [k, v.split(/[\s,]+/).filter(Boolean).map(Number)]),
  )
  const combos = Object.values(values).reduce((n, v) => n * v.length, 1)
  const wf = report.walk_forward

  return (
    <section className="section">
      <h3>Would tuning have worked on data it had never seen?</h3>
      <p>
        Each step picks the best settings on one period, then trades the next period with them. Only those unseen periods
        count.
      </p>
      <form
        className="fields controls"
        onSubmit={(e) => {
          e.preventDefault()
          void start(() =>
            api.walkForward(report.id, {
              objective,
              anchored,
              grid: values,
              in_months: inMonths ? Number(inMonths) : null,
              out_months: outMonths ? Number(outMonths) : null,
            }),
          )
        }}
      >
        <label className="field">
          <span>Pick settings by</span>
          <select value={objective} onChange={(e) => setObjective(e.target.value)}>
            {OBJECTIVES.map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          <span>Tuning months</span>
          <input type="number" min={1} max={120} placeholder="Automatic" value={inMonths} onChange={(e) => setInMonths(e.target.value)} />
        </label>
        <label className="field">
          <span>Unseen months</span>
          <input type="number" min={1} max={60} placeholder="Automatic" value={outMonths} onChange={(e) => setOutMonths(e.target.value)} />
        </label>
        {tunable.map((p) => (
          <label key={p.key} className="field">
            <span>{p.label}</span>
            <input required value={grid[p.key]} onChange={(e) => setGrid((g) => ({ ...g, [p.key]: e.target.value }))} />
          </label>
        ))}
        <label className="check">
          <input type="checkbox" checked={anchored} onChange={(e) => setAnchored(e.target.checked)} />
          Always tune from the first day
        </label>
        {job ? (
          <JobProgress job={job} onCancel={cancel} />
        ) : (
          <button className="primary" type="submit">
            {wf ? 'Run again' : 'Run walk-forward'} ({int(combos)} combinations)
          </button>
        )}
      </form>
      {error && <Notice level="high">{error}</Notice>}
      {wf && !job && <WalkForwardResult wf={wf} report={report} />}
    </section>
  )
}

function verdict(wf: WalkForward): string {
  const { tuned, fixed } = wf.summary
  const a = tuned.cagr_pct ?? tuned.return_pct
  const b = fixed.cagr_pct ?? fixed.return_pct
  const kept = wf.summary.efficiency_pct
  const first =
    a <= 0
      ? 'Tuned settings lost money on the unseen periods.'
      : a < b
        ? 'Tuning made results worse. The original settings did better on the same unseen periods.'
        : 'Tuned settings beat the original ones on the unseen periods.'
  const second =
    kept == null ? '' : ` On average ${pct(Math.max(kept, 0), 0)} of the yearly return seen while tuning carried over.`
  const third =
    wf.summary.distinct_choices > wf.summary.folds / 2
      ? ` The best settings changed often (${wf.summary.distinct_choices} different choices in ${wf.summary.folds} steps), a sign that they were fitted to noise.`
      : ''
  return first + second + third
}

function WalkForwardResult({ wf, report }: { wf: WalkForward; report: Report }) {
  const { tuned, fixed } = wf.summary
  const label = (key: string) => report.strategy.params.find((p) => p.key === key)?.label ?? key
  return (
    <>
      <div className="verdict">
        <strong>Result</strong>
        <p>{verdict(wf)}</p>
      </div>
      <h3>Unseen periods joined together</h3>
      <EquityChart
        curves={[
          { name: 'Tuned settings', days: wf.tuned_curve.day, values: wf.tuned_curve.equity, color: '#1f5f4a' },
          { name: 'Original settings', days: wf.base_curve.day, values: wf.base_curve.equity, color: '#b08d57' },
        ]}
      />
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
              <th className="n">Profitable steps</th>
            </tr>
          </thead>
          <tbody>
            {(
              [
                ['Tuned settings', tuned],
                ['Original settings', fixed],
              ] as const
            ).map(([name, m]) => (
              <tr key={name}>
                <th scope="row">{name}</th>
                <td className={`n ${tone(m.cagr_pct)}`}>{m.cagr_pct == null ? `${pct(m.return_pct)} total` : pct(m.cagr_pct)}</td>
                <td className="n">{pct(m.max_drawdown_pct)}</td>
                <td className="n">{num(m.profit_factor)}</td>
                <td className="n">{num(m.sharpe)}</td>
                <td className="n">{int(m.trades)}</td>
                <td className="n">
                  {m.profitable_folds} of {wf.summary.folds}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <h3>Step by step</h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Unseen period</th>
              {wf.tuned.map((k) => (
                <th key={k} className="n">
                  {label(k)}
                </th>
              ))}
              <th className="n">Return while tuning, a year</th>
              <th className="n">Unseen return</th>
              <th className="n">Original settings</th>
              <th className="n">Unseen trades</th>
            </tr>
          </thead>
          <tbody>
            {wf.folds.map((f) => (
              <tr key={f.fold}>
                <td>
                  {f.out_start} to {f.out_end}
                  <small className="sub">
                    tuned on {f.in_start} to {f.in_end}
                    {f.fallback && ', too few trades to choose, original settings used'}
                  </small>
                </td>
                {wf.tuned.map((k) => (
                  <td key={k} className="n">
                    {String(f.chosen[k])}
                  </td>
                ))}
                <td className="n">{pct(f.in.cagr_pct)}</td>
                <td className={`n ${tone(f.out.return_pct)}`}>{pct(f.out.return_pct)}</td>
                <td className={`n ${tone(f.base_out.return_pct)}`}>{pct(f.base_out.return_pct)}</td>
                <td className="n">{int(f.out.trades)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="hint">
        {int(wf.backtests)} backtests, {wf.in_months} months of tuning and {wf.out_months} unseen months per step, settings
        picked by {wf.objective_label.toLowerCase()}. Each step starts without open positions and closes them at its end.
      </p>
    </>
  )
}
