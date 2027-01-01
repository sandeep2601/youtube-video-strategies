import { useState, type ReactNode } from 'react'
import {
  EngineOffline,
  api,
  type AccountFirm,
  type AccountTerms,
  type AccountsConfig,
  type AccountsResult,
  type Meta,
  type RunCard,
} from './api'
import { FanChart } from './charts'
import { int, money, num, pct, rMultiple, tone } from './format'
import { useJob, useLoad } from './hooks'
import { JobProgress, Notice, OfflineNotice, Sources, Stat } from './ui'

type Method = 'bullet' | 'door'
type Form = Record<string, string>

const METHODS: [Method, string][] = [
  ['bullet', 'Golden Bullet: passing the evaluation'],
  ['door', 'Revolving Door: living off payouts'],
]

// kept outside the page so a visit to another page does not lose the form or the answer
const memory: { form: Form | null; result: AccountsResult | null } = { form: null, result: null }

export default function AccountsPage({ method }: { method: Method }) {
  const meta = useLoad(api.meta, 'meta')
  const runs = useLoad(api.runs, 'runs')
  const problem = meta.error ?? runs.error
  if (problem) {
    return problem instanceof EngineOffline ? (
      <OfflineNotice
        onRetry={() => {
          meta.reload()
          runs.reload()
        }}
      />
    ) : (
      <Notice level="high">{problem.message}</Notice>
    )
  }
  if (!meta.data || !runs.data) return <p className="loading">Loading…</p>
  return (
    <article className="panel">
      <header className="report-header">
        <p className="eyebrow">Prop accounts</p>
        <h2>Test the account method, not the entry</h2>
        <p className="lede">
          These two videos teach how to size evaluations and rotate funded accounts. Pick a trader, and both methods are
          compared with plainer ones on the same simulated trades.
        </p>
      </header>
      <Workspace method={method} meta={meta.data} runs={runs.data} />
    </article>
  )
}

/** The video risks just under the daily limit, so the default is nine tenths of it. */
const nearLimit = (terms: AccountTerms) => String(Math.round(terms.daily_loss_pct * 90) / 100)

const termFields = (t: AccountTerms): Form => ({
  size: String(t.size),
  fee: String(t.fee),
  targets: t.targets_pct.join(', '),
  daily: String(t.daily_loss_pct),
  max: String(t.max_loss_pct),
  minDays: String(t.min_days),
  split: String(t.split_pct),
  firstPayout: String(t.first_payout_days),
  payoutDays: String(t.payout_days),
  cap: t.payout_cap_pct == null ? '' : String(t.payout_cap_pct),
  goodDays: String(t.good_days),
  goodDay: String(t.good_day_pct),
  refund: t.fee_refund ? 'yes' : 'no',
  evalRisk: nearLimit(t),
})

const startForm = (firm: AccountFirm): Form => ({
  ...termFields(firm.terms),
  firm: firm.id,
  run: '',
  win: '25',
  reward: '3',
  perWeek: '4',
  cost: '0',
  fullWin: '',
  wins: '1',
  accounts: '5',
  pipeline: '5',
  onWeeks: '4',
  offWeeks: '1',
  payout: '3',
  rest: '1',
  drop: '5',
  fundedRisk: '1',
  budget: '5000',
  weeks: '52',
  paths: '10000',
})

const optional = (v: string) => (v.trim() === '' ? null : Number(v))

function toConfig(f: Form): AccountsConfig {
  return {
    run_id: f.run || null,
    model: { win_rate_pct: Number(f.win), reward: Number(f.reward), trades_per_week: Number(f.perWeek), cost_r: Number(f.cost) },
    terms: {
      size: Number(f.size),
      fee: Number(f.fee),
      targets_pct: f.targets.split(/[\s,]+/).filter(Boolean).map(Number),
      daily_loss_pct: Number(f.daily),
      max_loss_pct: Number(f.max),
      min_days: Number(f.minDays),
      split_pct: Number(f.split),
      first_payout_days: Number(f.firstPayout),
      payout_days: Number(f.payoutDays),
      payout_cap_pct: optional(f.cap),
      good_days: Number(f.goodDays),
      good_day_pct: Number(f.goodDay),
      fee_refund: f.refund === 'yes',
    },
    bullet: { kind: 'bullet', risk_pct: Number(f.evalRisk), full_win_r: optional(f.fullWin), wins_to_pass: Number(f.wins) },
    plan: {
      accounts: Number(f.accounts),
      pipeline: Number(f.pipeline),
      stagger: true,
      on_weeks: Number(f.onWeeks),
      off_weeks: Number(f.offWeeks),
      payout_pct: Number(f.payout),
      rest_weeks: Number(f.rest),
      drop_pct: optional(f.drop),
      funded_risk_pct: Number(f.fundedRisk),
      budget: Number(f.budget),
      weeks: Number(f.weeks),
    },
    paths: Number(f.paths),
  }
}

function Workspace({ method, meta, runs }: { method: Method; meta: Meta; runs: RunCard[] }) {
  const [form, setForm] = useState<Form>(() => memory.form ?? startForm(meta.prop_accounts[0]))
  const [result, setResult] = useState(memory.result)
  const { job, error, start, cancel } = useJob((text) => {
    memory.result = JSON.parse(text) as AccountsResult
    setResult(memory.result)
  })
  const firm = meta.prop_accounts.find((f) => f.id === form.firm) ?? meta.prop_accounts[0]
  const edit = (change: Form) =>
    setForm((old) => {
      memory.form = { ...old, ...change }
      return memory.form
    })
  const box = (key: string, label: string, props: { min?: number; max?: number; step?: string; hint?: string; blank?: string } = {}) => (
    <label className="field">
      <span>{label}</span>
      <input
        type="number"
        min={props.min ?? 0}
        max={props.max}
        step={props.step ?? 'any'}
        required={props.blank === undefined}
        placeholder={props.blank}
        value={form[key]}
        onChange={(e) => edit({ [key]: e.target.value })}
      />
      {props.hint && <small>{props.hint}</small>}
    </label>
  )
  const edge = (Number(form.win) / 100) * Number(form.reward) - (1 - Number(form.win) / 100) - Number(form.cost)

  return (
    <>
      <form
        onSubmit={(e) => {
          e.preventDefault()
          void start(() => api.accounts(toConfig(form)))
        }}
      >
        <section className="form-section">
          <h3>The trader</h3>
          <div className="fields">
            <label className="field wide">
              <span>Trades come from</span>
              <select value={form.run} onChange={(e) => edit({ run: e.target.value })}>
                <option value="">A simple trader with a win rate and a reward</option>
                {runs.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.name} ({r.config.start} to {r.config.end})
                  </option>
                ))}
              </select>
              {form.run && <small>Random eight-week stretches of this report are joined, so its good and bad periods stay together.</small>}
            </label>
            {!form.run && (
              <>
                {box('win', 'Win rate (%)', { max: 100 })}
                {box('reward', 'Reward for each 1 risked', { min: 0.1 })}
                {box('perWeek', 'Trades a week', { min: 1, max: 50, step: '1' })}
                {box('cost', 'Costs per trade (R)', { max: 2 })}
              </>
            )}
          </div>
          {!form.run && (
            <>
              <div className="quick">
                <button type="button" onClick={() => edit({ win: '25', reward: '3', perWeek: '4' })}>
                  No edge: 25% at 1:3
                </button>
                <button type="button" onClick={() => edit({ win: '40', reward: '3', perWeek: '4' })}>
                  The video’s trader: 40% at 1:3
                </button>
              </div>
              {Number.isFinite(edge) && (
                <p className="hint">This trader averages {rMultiple(edge)} a trade before any account rules.</p>
              )}
            </>
          )}
        </section>

        <section className="form-section">
          <h3>The firm</h3>
          <div className="fields">
            <label className="field wide">
              <span>Program</span>
              <select
                value={form.firm}
                onChange={(e) => {
                  const next = meta.prop_accounts.find((f) => f.id === e.target.value)
                  if (next) edit({ ...termFields(next.terms), firm: next.id })
                }}
              >
                {meta.prop_accounts.map((f) => (
                  <option key={f.id} value={f.id}>
                    {f.firm}: {f.program}
                  </option>
                ))}
              </select>
            </label>
            {box('fee', 'Evaluation fee ($)', { min: 1 })}
          </div>
          <Notice level="high">
            <strong>{firm.firm} on this method.</strong> {method === 'bullet' ? firm.bullet_rule : firm.door_rule}
          </Notice>
          <details>
            <summary>All terms, notes and sources</summary>
            <div className="fields controls">
              {box('size', 'Account size ($)', { min: 1 })}
              <label className="field">
                <span>Profit target of each phase (%)</span>
                <input required pattern="[0-9., ]+" value={form.targets} onChange={(e) => edit({ targets: e.target.value })} />
              </label>
              {box('daily', 'Daily loss limit (%)', { min: 0.1 })}
              {box('max', 'Maximum loss (%)', { min: 0.1 })}
              {box('minDays', 'Minimum days per phase', { step: '1' })}
              {box('split', 'Your share of profit (%)', { min: 1, max: 100 })}
              {box('firstPayout', 'Days to the first payout', { step: '1' })}
              {box('payoutDays', 'Days between payouts', { step: '1' })}
              {box('cap', 'Most profit paid per cycle (%)', { blank: 'No limit' })}
              {box('goodDays', 'Profitable days needed per cycle', { step: '1' })}
              {box('goodDay', 'A profitable day makes at least (%)')}
              <label className="field">
                <span>Fee returned with first payout</span>
                <select value={form.refund} onChange={(e) => edit({ refund: e.target.value })}>
                  <option value="yes">Yes</option>
                  <option value="no">No</option>
                </select>
              </label>
            </div>
            <p>{firm.note}</p>
            <p className="hint">
              Checked {firm.checked}.{' '}
              {firm.unverified.includes('fee') && 'The fee in dollars comes from a third-party page. '}
              {firm.unverified.includes('split_pct') && 'The profit share comes from a third-party page.'}
            </p>
            <Sources items={firm.sources} />
          </details>
        </section>

        <section className="form-section">
          <h3>The method</h3>
          <div className="fields">
            {box('evalRisk', 'Most risk on one evaluation trade (%)', { min: 0.1, max: 50, hint: 'The video stays just under the daily loss limit.' })}
            {method === 'bullet' ? (
              <>
                {box('fullWin', 'A full win pays (R)', { min: 0.1, blank: 'The trader’s own win', hint: 'Half at 1:3 and half at 1:10 pays 6.5.' })}
                {box('wins', 'Winning trades to pass', { min: 1, max: 10, step: '1' })}
              </>
            ) : (
              <>
                {box('accounts', 'Funded accounts', { min: 1, max: 20, step: '1', hint: `${firm.firm} allows ${firm.max_funded} of $100,000.` })}
                {box('pipeline', 'Evaluations running or waiting', { min: 1, max: 20, step: '1' })}
                {box('payout', 'Take the payout at (%)', { min: 0.1 })}
                {box('onWeeks', 'Weeks on', { min: 1, max: 52, step: '1' })}
                {box('offWeeks', 'Weeks off', { max: 52, step: '1' })}
                {box('rest', 'Weeks offline after a payout', { max: 26, step: '1', hint: 'My assumption; the video gives no length.' })}
                {box('drop', 'Drop an account at a loss of (%)', { min: 0.1, blank: 'Never', hint: 'My assumption; the video gives no level.' })}
                {box('fundedRisk', 'Risk per funded trade (%)', { min: 0.1, max: 20 })}
                {box('budget', 'Starting money for fees ($)', { min: 1 })}
                {box('weeks', 'Weeks simulated', { min: 4, max: 260, step: '1' })}
              </>
            )}
            <label className="field">
              <span>Simulations</span>
              <select value={form.paths} onChange={(e) => edit({ paths: e.target.value })}>
                <option value="1000">1,000</option>
                <option value="10000">10,000</option>
                <option value="20000">20,000</option>
              </select>
            </label>
          </div>
          <div className="quick">
            {job ? (
              <JobProgress job={job} onCancel={cancel} />
            ) : (
              <button className="primary" type="submit">
                {result ? 'Simulate again' : 'Simulate both methods'}
              </button>
            )}
          </div>
          {error && <Notice level="high">{error}</Notice>}
        </section>
      </form>

      <nav className="section-tabs" aria-label="Method">
        {METHODS.map(([key, label]) => (
          <a key={key} href={`#/accounts/${key}`} className={method === key ? 'active' : ''} aria-current={method === key ? 'page' : undefined}>
            {label}
          </a>
        ))}
      </nav>
      {result && !job && <Trader result={result} />}
      {result && !job && (method === 'bullet' ? <Bullet result={result} /> : <Door result={result} />)}
      {!result && !job && <p className="hint">Results appear here.</p>}
    </>
  )
}

function Trader({ result }: { result: AccountsResult }) {
  const t = result.trader
  return (
    <p>
      {t.name ? `Trades from “${t.name}”` : 'Simple trader'}: {rMultiple(t.expectancy_r)} a trade on average, {pct(t.win_rate_pct, 0)}{' '}
      winners, {num(t.trades_per_week, 1)} trades a week.
      {t.trades != null && ` The report has ${int(t.trades)} trades in ${int(t.weeks)} weeks.`}
    </p>
  )
}

function Bullet({ result }: { result: AccountsResult }) {
  const [phase, setPhase] = useState(0)
  const { terms, bullet: setup } = result.config
  const [bullet] = result.evaluations
  const names = { bullet: 'Golden Bullet', large: `${num(setup.risk_pct, 1)}% on every trade`, small: '1% on every trade' }
  return (
    <section className="section">
      <div className="stat-grid four">
        <Stat label="Golden Bullet reaches a funded account" value={pct(bullet.pass_pct, 0)} />
        <Stat label="Passes phase 1" value={pct(bullet.phase1_pct, 0)} />
        <Stat label="Trading days when it passes, typical" value={int(bullet.median_days)} />
        <Stat label="Fees per funded account" value={money(bullet.fee_per_funded)} />
      </div>
      <h3>Compared with plain sizing</h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Sizing</th>
              <th className="n">Passes phase 1</th>
              <th className="n">Passes every phase</th>
              <th className="n">Fails on the daily limit</th>
              <th className="n">Undecided after 3 years</th>
              <th className="n">Typical days to pass</th>
              <th className="n">Trades used</th>
              <th className="n">Fees per funded account</th>
            </tr>
          </thead>
          <tbody>
            {result.evaluations.map((e) => (
              <tr key={e.key}>
                <th scope="row">{names[e.key]}</th>
                <td className="n">{pct(e.phase1_pct)}</td>
                <td className="n">
                  {pct(e.pass_pct)} <small>±{num(e.margin_pct, 1)}</small>
                </td>
                <td className="n">{pct(e.fail_daily_pct)}</td>
                <td className="n">{pct(e.open_pct)}</td>
                <td className="n">{int(e.median_days)}</td>
                <td className="n">{num(e.average_trades, 1)}</td>
                <td className="n">{money(e.fee_per_funded)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="hint">
        A trader with no edge, stopped exactly at the loss limit, would pass every phase {pct(result.no_edge_pct, 0)} of the time
        whatever the sizing. Large trades can end beyond the limit, and that extra loss is the firm’s, so they can score a
        little higher.
      </p>

      <h3>The sheet: a losing start</h3>
      {result.ladder.length > 1 && (
        <div className="section-tabs small" role="group" aria-label="Phase">
          {result.ladder.map((_, i) => (
            <button key={i} type="button" className={i === phase ? 'active' : ''} aria-pressed={i === phase} onClick={() => setPhase(i)}>
              Phase {i + 1}, target {num(terms.targets_pct[i], 0)}%
            </button>
          ))}
        </div>
      )}
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Trade</th>
              <th className="n">Balance</th>
              <th className="n">Risk</th>
              <th className="n">Balance after a full win</th>
              <th className="n">Balance after a loss</th>
              <th>After a loss</th>
            </tr>
          </thead>
          <tbody>
            {result.ladder[phase].map((r) => (
              <tr key={r.trade}>
                <td>{r.trade}</td>
                <td className="n">{money(r.balance)}</td>
                <td className="n">
                  {money(r.risk)} ({pct(r.risk_pct)})
                </td>
                <td className="n">{money(r.after_win)}</td>
                <td className="n">{money(r.after_loss)}</td>
                <td>
                  {r.fails ? <span className="tag failed">Account failed</span> : 'Still open'}
                  {r.limited && <small className="sub">risk held at your maximum</small>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="hint">
        A full win pays {num(setup.full_win_r, 2)}R and {setup.wins_to_pass === 1 ? 'one win passes' : `${setup.wins_to_pass} wins pass`}. The
        next risk is the distance to the target divided by what the remaining wins pay.
      </p>
      <Limits>
        <li>Only closed results count. An open loss can break a limit before the trade closes, so real failure odds are higher.</li>
        <li>After a losing start to the day, a trade whose loss would reach the daily limit is skipped.</li>
        <li>Once the target is reached, the remaining minimum days are assumed to pass with tiny trades.</li>
      </Limits>
    </section>
  )
}

const ACCOUNT_NAMES = {
  door: 'Revolving Door, as taught',
  together: 'Same accounts, all traded together',
  keep: 'Revolving Door, never dropping an account',
  steady: 'Revolving Door, evaluations at 1% risk',
  single: 'One account at a time, 1% risk',
}

function Door({ result }: { result: AccountsResult }) {
  const [shown, setShown] = useState<keyof typeof ACCOUNT_NAMES>('door')
  const { plan } = result.config
  const pick = result.accounts.find((a) => a.key === shown) ?? result.accounts[0]
  return (
    <section className="section">
      <div className="section-tabs small" role="group" aria-label="Way of running the accounts">
        {result.accounts.map((a) => (
          <button key={a.key} type="button" className={a.key === shown ? 'active' : ''} aria-pressed={a.key === shown} onClick={() => setShown(a.key)}>
            {ACCOUNT_NAMES[a.key]}
          </button>
        ))}
      </div>
      <div className="stat-grid four">
        <Stat label={`Average cash result after ${plan.weeks} weeks`} value={money(pick.net.mean)} tone={tone(pick.net.mean)} />
        <Stat label="Middle result" value={money(pick.net.p50)} tone={tone(pick.net.p50)} />
        <Stat label="Chance of losing money" value={pct(pick.loss_pct, 0)} />
        {pick.refusal_pct ? (
          <Stat label="of payouts refused would use up the average profit" value={pct(pick.refusal_pct, 0)} />
        ) : (
          <Stat label="of simulations never saw a payout" value={pct(pick.no_payout_pct, 0)} />
        )}
      </div>
      <h3>Cash after fees and payouts</h3>
      <FanChart mc={{ fan: pick.fan }} capital={0} />
      <p>
        On average {num(pick.bought, 1)} evaluations were bought, {num(pick.funded, 1)} accounts were funded and{' '}
        {num(pick.payouts, 1)} payouts arrived. {num(pick.lost, 1)} funded accounts broke a loss limit and {num(pick.dropped, 1)}{' '}
        were dropped. {pct(pick.no_payout_pct, 0)} of the simulations never saw a payout.
      </p>
      <h3>Every way of running them, on the same trades</h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Method</th>
              <th className="n">Average result</th>
              <th className="n">Middle</th>
              <th className="n">Worst 5%</th>
              <th className="n">Best 5%</th>
              <th className="n">Loses money</th>
              <th className="n">Fees</th>
              <th className="n">Payouts and refunds</th>
            </tr>
          </thead>
          <tbody>
            {result.accounts.map((a) => (
              <tr key={a.key} className={a.key === shown ? 'selected' : ''}>
                <th scope="row">{ACCOUNT_NAMES[a.key]}</th>
                <td className={`n ${tone(a.net.mean)}`}>
                  {money(a.net.mean)} <small>±{int(a.margin)}</small>
                </td>
                <td className={`n ${tone(a.net.p50)}`}>{money(a.net.p50)}</td>
                <td className={`n ${tone(a.net.p5)}`}>{money(a.net.p5)}</td>
                <td className={`n ${tone(a.net.p95)}`}>{money(a.net.p95)}</td>
                <td className="n">{pct(a.loss_pct, 0)}</td>
                <td className="n">{money(a.fees)}</td>
                <td className="n">{money(a.paid + a.refunds)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Limits>
        <li>
          Profit here comes from the account rules: a losing account costs its fee, and the firm carries the rest. It assumes
          every payout is paid. The notice above shows what the firm’s own rules say about this method.
        </li>
        <li>Everything starts with {money(plan.budget)} and no funded account. At most one evaluation is bought a day, while the money lasts.</li>
        <li>All accounts copy the same trades. Evaluations risk {num(result.config.bullet.risk_pct, 1)}% a trade unless the name says 1%.</li>
        <li>Only closed results count. Open losses, news rules and limits on the number of accounts are left out.</li>
        <li>Profit still inside funded accounts at the end is not counted.</li>
      </Limits>
    </section>
  )
}

function Limits({ children }: { children: ReactNode }) {
  return (
    <>
      <h3>How to read this</h3>
      <ul>{children}</ul>
    </>
  )
}
