import { useState } from 'react'
import { EngineOffline, api, type Meta, type PortfolioCard, type PortfolioLimits, type RunCard } from './api'
import { int, money, num, pct, tone } from './format'
import { useJob, useLoad } from './hooks'
import { JobProgress, Notice, OfflineNotice } from './ui'

const MAX_STRATEGIES = 8

const LIMITS: [keyof PortfolioLimits, string, string, string][] = [
  ['max_open_risk_pct', 'Open risk, all trades (%)', '0.1', 'What would be lost if every stop were hit.'],
  ['max_class_risk_pct', 'Open risk, one kind of market (%)', '0.1', 'Kinds are indexes, metals, energy and crypto.'],
  ['max_open_trades', 'Open trades', '1', ''],
  ['max_per_market', 'Open trades in one market', '1', ''],
  ['daily_stop_pct', 'Daily loss stop (%)', '0.1', 'Closes everything and waits for the next trading day.'],
]

type Form = {
  name: string
  picks: { id: string; share: string }[]
  capital: string
  start: string
  end: string
  broker: string
  firm: string
  limits: Record<keyof PortfolioLimits, string>
}

const EMPTY: Form = {
  name: '',
  picks: [],
  capital: '100000',
  start: '',
  end: '',
  broker: '',
  firm: '',
  limits: { max_open_risk_pct: '', max_class_risk_pct: '', max_open_trades: '', max_per_market: '', daily_stop_pct: '' },
}

// kept outside the page so a visit to a report does not lose the form
const memory: { form: Form } = { form: EMPTY }

const evenly = (ids: string[]) => ids.map((id) => ({ id, share: String(Math.floor(1000 / ids.length) / 10) }))

export default function PortfolioPage() {
  const meta = useLoad(api.meta, 'meta')
  const runs = useLoad(api.runs, 'runs')
  const saved = useLoad(api.portfolios, 'portfolios')
  const problem = meta.error ?? runs.error ?? saved.error
  if (problem) {
    return problem instanceof EngineOffline ? (
      <OfflineNotice
        onRetry={() => {
          meta.reload()
          runs.reload()
          saved.reload()
        }}
      />
    ) : (
      <Notice level="high">{problem.message}</Notice>
    )
  }
  if (!meta.data || !runs.data || !saved.data) return <p className="loading">Loading…</p>
  return (
    <article className="panel">
      <header className="report-header">
        <p className="eyebrow">Portfolio</p>
        <h2>Several strategies, one account</h2>
        <p className="lede">
          Choose saved reports and trade them together. They share the money, the margin and the limits you set here.
        </p>
      </header>
      {runs.data.length === 0 ? (
        <p>
          This page starts from saved reports. <a href="#/backtest">Run a backtest first</a>.
        </p>
      ) : (
        <Builder meta={meta.data} runs={runs.data} />
      )}
      {saved.data.length > 0 && <Saved items={saved.data} onChange={saved.reload} />}
    </article>
  )
}

function Builder({ meta, runs }: { meta: Meta; runs: RunCard[] }) {
  const [form, setForm] = useState<Form>(() => ({
    ...memory.form,
    picks: memory.form.picks.filter((p) => runs.some((r) => r.id === p.id)),
  }))
  const { job, error, start, cancel } = useJob((id) => {
    window.location.hash = `#/portfolio/${id}`
  })
  const edit = (change: Partial<Form>) =>
    setForm((old) => {
      memory.form = { ...old, ...change }
      return memory.form
    })
  const pick = (ids: string[]) => edit({ picks: evenly(ids), start: '', end: '' })

  const ids = form.picks.map((p) => p.id)
  const chosen = ids.flatMap((id) => runs.find((r) => r.id === id) ?? [])
  const first = chosen.reduce((a, r) => (r.config.start > a ? r.config.start : a), '')
  const last = chosen.reduce((a, r) => (a === '' || r.config.end < a ? r.config.end : a), '')
  const apart = chosen.length > 0 && first >= last
  const total = form.picks.reduce((sum, p) => sum + Number(p.share), 0)
  const minute = chosen.some((r) => r.config.timeframe === '1m')

  function submit() {
    void start(() =>
      api.combine({
        name: form.name.trim(),
        sleeves: form.picks.map((p) => ({ run_id: p.id, share_pct: Number(p.share) })),
        capital: Number(form.capital),
        start: form.start || first,
        end: form.end || last,
        broker: form.broker || null,
        limits: Object.fromEntries(
          Object.entries(form.limits).map(([k, v]) => [k, v.trim() === '' ? null : Number(v)]),
        ) as PortfolioLimits,
        prop_firm: form.firm || null,
      }),
    )
  }

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        submit()
      }}
    >
      <section className="form-section">
        <h3>Strategies</h3>
        {chosen.length > 0 && (
          <div className="table-scroll">
            <table className="ranges">
              <thead>
                <tr>
                  <th>Report</th>
                  <th className="n">Return a year</th>
                  <th className="n">Max drawdown</th>
                  <th>Share of the account (%)</th>
                  <th aria-label="Remove" />
                </tr>
              </thead>
              <tbody>
                {chosen.map((r, i) => (
                  <tr key={r.id}>
                    <td>
                      {r.name}
                      <small className="sub">
                        {r.config.start} to {r.config.end} · {r.config.timeframe === '1d' ? 'daily' : r.config.timeframe} bars ·{' '}
                        {r.broker_name}
                      </small>
                    </td>
                    <td className={`n ${tone(r.card.cagr_pct)}`}>{pct(r.card.cagr_pct)}</td>
                    <td className="n">{pct(r.card.max_drawdown_pct)}</td>
                    <td>
                      <input
                        type="number"
                        min={0.1}
                        max={100}
                        step="any"
                        required
                        aria-label={`Share of ${r.name}`}
                        value={form.picks[i].share}
                        onChange={(e) =>
                          edit({ picks: form.picks.map((p) => (p.id === r.id ? { ...p, share: e.target.value } : p)) })
                        }
                      />
                    </td>
                    <td>
                      <button
                        className="quiet"
                        type="button"
                        aria-label={`Remove ${r.name}`}
                        onClick={() => pick(ids.filter((id) => id !== r.id))}
                      >
                        Remove
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        {ids.length < MAX_STRATEGIES && (
          <div className="fields">
            <label className="field wide">
              <span>{chosen.length ? 'Add another report' : 'Add a report'}</span>
              <select value="" onChange={(e) => e.target.value && pick([...ids, e.target.value])}>
                <option value="">Choose a saved report</option>
                {runs
                  .filter((r) => !ids.includes(r.id))
                  .map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.name} ({r.config.start} to {r.config.end}, {pct(r.card.return_pct, 0)})
                    </option>
                  ))}
              </select>
            </label>
          </div>
        )}
        {chosen.length > 0 && (
          <p className="hint">
            At 50%, a strategy sizes its trades as if half of the account were its own. Shares add up to {num(total, 1)}%.
            Adding or removing a report splits them evenly again.
          </p>
        )}
        {apart && <Notice level="high">These reports have no dates in common.</Notice>}
      </section>

      {chosen.length > 0 && !apart && (
        <>
          <section className="form-section">
            <h3>Account</h3>
            <div className="fields">
              <label className="field">
                <span>Starting capital ($)</span>
                <input type="number" min={1} step="any" required value={form.capital} onChange={(e) => edit({ capital: e.target.value })} />
              </label>
              <label className="field">
                <span>From</span>
                <input type="date" min={first} max={last} value={form.start || first} onChange={(e) => edit({ start: e.target.value })} />
              </label>
              <label className="field">
                <span>To</span>
                <input type="date" min={first} max={last} value={form.end || last} onChange={(e) => edit({ end: e.target.value })} />
                <small>
                  The reports share {first} to {last}.
                </small>
              </label>
              <label className="field">
                <span>Costs</span>
                <select value={form.broker} onChange={(e) => edit({ broker: e.target.value })}>
                  <option value="">As in each report</option>
                  {meta.brokers.map((b) => (
                    <option key={b.id} value={b.id}>
                      {b.name} for all
                    </option>
                  ))}
                </select>
              </label>
              <label className="field">
                <span>Prop-firm challenge</span>
                <select value={form.firm} onChange={(e) => edit({ firm: e.target.value })}>
                  <option value="">None</option>
                  {meta.prop_firms.map((f) => (
                    <option key={f.id} value={f.id}>
                      {f.firm}: {f.program}
                    </option>
                  ))}
                </select>
              </label>
            </div>
          </section>

          <section className="form-section">
            <h3>Limits for the whole account</h3>
            <div className="fields">
              {LIMITS.map(([key, label, step, hint]) => (
                <label key={key} className="field">
                  <span>{label}</span>
                  <input
                    type="number"
                    min={step}
                    max={key === 'max_per_market' ? 8 : 100}
                    step={step === '1' ? '1' : 'any'}
                    placeholder="No limit"
                    value={form.limits[key]}
                    onChange={(e) => edit({ limits: { ...form.limits, [key]: e.target.value } })}
                  />
                  {hint && <small>{hint}</small>}
                </label>
              ))}
            </div>
            <p className="hint">
              A trade that does not fit under a risk limit is made smaller, or skipped when less than half of it fits.
            </p>
          </section>
          <div className="run-bar">
            <label className="field">
              <span>Name</span>
              <input maxLength={120} placeholder="Optional" value={form.name} onChange={(e) => edit({ name: e.target.value })} />
            </label>
            {job ? (
              <JobProgress job={job} onCancel={cancel} />
            ) : (
              <button className="primary" type="submit">
                Run them together
              </button>
            )}
            {minute && !job && <p className="hint">Reports with one-minute bars can take a few minutes.</p>}
            {error && <Notice level="high">{error}</Notice>}
          </div>
        </>
      )}
    </form>
  )
}

function Saved({ items, onChange }: { items: PortfolioCard[]; onChange: () => void }) {
  const [problem, setProblem] = useState<string | null>(null)

  async function remove(item: PortfolioCard) {
    if (!window.confirm(`Delete “${item.name}”? Its report cannot be recovered.`)) return
    try {
      await api.removePortfolio(item.id)
      onChange()
    } catch (error) {
      setProblem((error as Error).message)
    }
  }

  return (
    <section className="form-section saved-list">
      <h3>Saved portfolios</h3>
      {problem && <Notice level="high">{problem}</Notice>}
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Portfolio</th>
              <th className="n">Net profit</th>
              <th className="n">Return a year</th>
              <th className="n">Max drawdown</th>
              <th className="n">Sharpe</th>
              <th className="n">Trades</th>
              <th>Prop check</th>
              <th aria-label="Delete" />
            </tr>
          </thead>
          <tbody>
            {items.map((p) => (
              <tr key={p.id}>
                <td>
                  <a href={`#/portfolio/${p.id}`}>{p.name}</a>
                  <small className="sub">
                    {p.start} to {p.end} · {p.sleeves.join(', ')}
                  </small>
                </td>
                <td className={`n ${tone(p.card.net_profit)}`}>{money(p.card.net_profit)}</td>
                <td className={`n ${tone(p.card.cagr_pct)}`}>{pct(p.card.cagr_pct)}</td>
                <td className="n">{pct(p.card.max_drawdown_pct)}</td>
                <td className="n">{num(p.card.sharpe)}</td>
                <td className="n">{int(p.card.trades)}</td>
                <td>{p.prop ? <span className={`tag ${p.prop}`}>{p.prop}</span> : '–'}</td>
                <td>
                  <button className="quiet" type="button" aria-label={`Delete ${p.name}`} onClick={() => remove(p)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
