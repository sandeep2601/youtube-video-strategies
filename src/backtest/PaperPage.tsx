import { useState } from 'react'
import { EngineOffline, api, type Meta, type PaperCard, type PortfolioCard, type RunCard } from './api'
import { int, money, pct, tone } from './format'
import { useJob, useLive, useLoad } from './hooks'
import { PAPER_STATUS } from './paper'
import { JobProgress, Notice, OfflineNotice } from './ui'

export default function PaperPage() {
  const meta = useLoad(api.meta, 'meta')
  const runs = useLoad(api.runs, 'runs')
  const portfolios = useLoad(api.portfolios, 'portfolios')
  const sessions = useLive(api.paperSessions, 'paper', 5000)
  const problem = meta.error ?? runs.error ?? portfolios.error ?? sessions.error
  if (problem) {
    return problem instanceof EngineOffline ? (
      <OfflineNotice
        onRetry={() => {
          meta.reload()
          runs.reload()
          portfolios.reload()
          sessions.reload()
        }}
      />
    ) : (
      <Notice level="high">{problem.message}</Notice>
    )
  }
  if (!meta.data || !runs.data || !portfolios.data || !sessions.data) return <p className="loading">Loading…</p>
  return (
    <article className="panel">
      <header className="report-header">
        <p className="eyebrow">Paper trading</p>
        <h2>Strategies on live prices, without money</h2>
        <p className="lede">
          A session continues a saved report on live MetaTrader 5 prices, with the same strategy code. It only reads prices
          and never places an order.
        </p>
      </header>
      {sessions.data.length > 0 && <Sessions items={sessions.data} />}
      {runs.data.length === 0 ? (
        <p>
          A session starts from a saved report. <a href="#/backtest">Run a backtest first</a>.
        </p>
      ) : (
        <Starter meta={meta.data} runs={runs.data} portfolios={portfolios.data} />
      )}
    </article>
  )
}

function Sessions({ items }: { items: PaperCard[] }) {
  return (
    <section className="form-section saved-list">
      <h3>Sessions</h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Session</th>
              <th>Status</th>
              <th className="n">Account</th>
              <th className="n">Since the start</th>
              <th className="n">Open trades</th>
              <th className="n">Closed trades</th>
              <th>Prop check</th>
            </tr>
          </thead>
          <tbody>
            {items.map((s) => {
              const result = s.equity == null ? null : s.equity - s.capital
              return (
                <tr key={s.id}>
                  <td>
                    <a href={`#/paper/${s.id}`}>{s.name}</a>
                    {s.strategies.join(', ') !== s.name && <small className="sub">{s.strategies.join(', ')}</small>}
                  </td>
                  <td>{s.status === 'running' && s.message ? 'Waiting' : PAPER_STATUS[s.status]}</td>
                  <td className="n">{money(s.equity)}</td>
                  <td className={`n ${tone(result)}`}>{money(result)}</td>
                  <td className="n">{int(s.open)}</td>
                  <td className="n">{int(s.trades)}</td>
                  <td>{s.prop ? <span className={`tag ${s.prop}`}>{s.prop}</span> : '–'}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </section>
  )
}

function Starter({ meta, runs, portfolios }: { meta: Meta; runs: RunCard[]; portfolios: PortfolioCard[] }) {
  const mt5 = useLoad(api.mt5, 'mt5')
  const [source, setSource] = useState('')
  const [name, setName] = useState('')
  const [capital, setCapital] = useState('100000')
  const [broker, setBroker] = useState<string | null>(null)
  const [firm, setFirm] = useState('')
  const { job, error, start } = useJob((id) => {
    window.location.hash = `#/paper/${id}`
  })

  const squash = (v: string) => v.split('(')[0].toLowerCase().replace(/[^a-z]/g, '')
  const own = mt5.data && meta.brokers.find((b) => squash(mt5.data!.company).startsWith(squash(b.name)))
  const costs = broker ?? own?.id ?? ''
  const [kind, id] = source.split(':')
  const run = kind === 'run' ? runs.find((r) => r.id === id) : undefined

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        void start(() =>
          api.startPaper({
            name: name.trim(),
            run_id: kind === 'run' ? id : null,
            portfolio_id: kind === 'portfolio' ? id : null,
            capital: Number(capital),
            broker: costs || null,
            prop_firm: firm || null,
          }),
        )
      }}
    >
      <section className="form-section">
        <h3>Start a session</h3>
        {mt5.error ? (
          <Notice level="high">
            {mt5.error.message}{' '}
            <button type="button" onClick={mt5.reload}>
              Check again
            </button>
          </Notice>
        ) : (
          <p className="hint">
            {mt5.data ? `Prices come from ${mt5.data.company}, server ${mt5.data.server}.` : 'Checking MetaTrader 5…'}
          </p>
        )}
        <div className="fields">
          <label className="field wide">
            <span>What to trade</span>
            <select required value={source} onChange={(e) => setSource(e.target.value)}>
              <option value="">Choose a saved report or portfolio</option>
              {portfolios.length > 0 && (
                <optgroup label="Portfolios, with their shares and limits">
                  {portfolios.map((p) => (
                    <option key={p.id} value={`portfolio:${p.id}`}>
                      {p.name}
                    </option>
                  ))}
                </optgroup>
              )}
              <optgroup label="Single reports">
                {runs.map((r) => (
                  <option key={r.id} value={`run:${r.id}`}>
                    {r.name} ({pct(r.card.return_pct, 0)}, {int(r.card.trades)} trades)
                  </option>
                ))}
              </optgroup>
            </select>
            {run && (
              <small>
                {run.config.markets.join(', ')} · {run.config.timeframe === '1d' ? 'daily' : run.config.timeframe} bars · settings
                as in the report
              </small>
            )}
          </label>
          <label className="field">
            <span>Starting capital ($)</span>
            <input type="number" min={1} step="any" required value={capital} onChange={(e) => setCapital(e.target.value)} />
          </label>
          <label className="field">
            <span>Costs</span>
            <select value={costs} onChange={(e) => setBroker(e.target.value)}>
              <option value="">As in the report</option>
              {meta.brokers.map((b) => (
                <option key={b.id} value={b.id}>
                  {b.name}
                </option>
              ))}
            </select>
            <small>Commission, swap and slippage. The spread is always the live one.</small>
          </label>
          <label className="field">
            <span>Prop-firm challenge</span>
            <select value={firm} onChange={(e) => setFirm(e.target.value)}>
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
      <div className="run-bar">
        <label className="field">
          <span>Name</span>
          <input maxLength={120} placeholder="Optional" value={name} onChange={(e) => setName(e.target.value)} />
        </label>
        {job ? (
          <JobProgress job={job} />
        ) : (
          <button className="primary" type="submit" disabled={!!mt5.error}>
            Start paper trading
          </button>
        )}
        {error && <Notice level="high">{error}</Notice>}
      </div>
    </form>
  )
}
