import { useState, type ReactNode } from 'react'
import {
  COST_FIELDS,
  EngineOffline,
  api,
  type CostField,
  type Meta,
  type Mt5Status,
  type Param,
  type ParamValue,
  type PropRules,
  type RunConfig,
  type StrategyMeta,
} from './api'
import { useJob, useLoad } from './hooks'
import { JobProgress, Notice, OfflineNotice, Sources } from './ui'

type Form = {
  name: string
  params: Record<string, string | boolean>
  source: string
  timeframe: string
  markets: string[]
  start: string
  end: string
  capital: string
  broker: string
  costs: Record<string, Partial<Record<CostField, string>>>
  costScaling: 'price' | 'fixed'
  dataSpread: boolean
  propFirm: string
  rules: PropRules | null
}

const iso = (d: Date) => d.toISOString().slice(0, 10)
const yearsBack = (end: string, years: number) =>
  iso(new Date(new Date(end).getTime() - years * 365.25 * 86_400_000))

const span = (years: number) => (years < 1 ? `${Math.round(years * 12)} months` : `${years} years`)

/** Settings handed over in the address, such as `entry_days:30,atr_mult:2.5`. */
const parseSet = (set?: string) =>
  Object.fromEntries((set ?? '').split(',').filter(Boolean).map((pair) => pair.split(':') as [string, string]))

function initialForm(strategy: StrategyMeta, saved?: RunConfig, set?: string): Form {
  const chosen = parseSet(set)
  const end = iso(new Date())
  const text = (v: ParamValue) => (typeof v === 'boolean' ? v : String(v))
  return {
    name: '',
    params: Object.fromEntries(
      strategy.params.map((p) => [p.key, chosen[p.key] ?? text(saved?.params[p.key] ?? p.default)]),
    ),
    source: saved?.source ?? strategy.default_source,
    timeframe: saved?.timeframe ?? strategy.default_timeframe,
    markets: saved?.markets ?? strategy.markets,
    start: saved?.start ?? yearsBack(end, strategy.default_years),
    end: saved?.end ?? end,
    capital: String(saved?.capital ?? 100_000),
    // MT5 prices come from the user's Quant Tekel account, so its costs belong with them
    broker: saved?.broker ?? (strategy.default_source === 'mt5' ? 'quanttekel' : 'icmarkets'),
    costs: Object.fromEntries(
      Object.entries(saved?.costs ?? {}).map(([market, values]) => [
        market,
        Object.fromEntries(
          Object.entries(values)
            .filter(([, v]) => v != null)
            .map(([k, v]) => [k, String(v)]),
        ),
      ]),
    ),
    costScaling: saved?.cost_scaling ?? 'price',
    dataSpread: saved?.use_data_spread ?? true,
    propFirm: saved?.prop_firm ?? (saved?.prop_rules ? 'custom' : ''),
    rules: saved?.prop_rules ?? null,
  }
}

const EMPTY_RULES: PropRules = {
  profit_target_pct: 8,
  daily_loss_pct: 5,
  daily_loss_basis: 'max_balance_equity',
  daily_loss_action: 'fail',
  max_loss_pct: 10,
  floating_loss_pct: null,
  drawdown_type: 'static',
  trail_locks_at_start: false,
  consistency_pct: null,
  min_days: null,
  max_days: null,
  overnight_allowed: true,
  weekend_allowed: true,
  flat_by: null,
}

export default function BacktestPage({ strategy: slug, from, set }: { strategy?: string; from?: string; set?: string }) {
  const meta = useLoad(api.meta, 'meta')
  const saved = useLoad(() => (from ? api.run(from) : Promise.resolve(null)), from ?? '')
  const problem = meta.error ?? saved.error
  if (problem) {
    return problem instanceof EngineOffline ? (
      <OfflineNotice onRetry={meta.reload} />
    ) : (
      <Notice level="high">{problem.message}</Notice>
    )
  }
  if (!meta.data || (from && !saved.data)) return <p className="loading">Loading…</p>
  const wanted = saved.data?.config.strategy ?? slug
  const strategy = meta.data.strategies.find((s) => s.slug === wanted) ?? meta.data.strategies[0]
  return (
    <BacktestForm
      key={`${strategy.slug}-${from ?? ''}-${set ?? ''}`}
      meta={meta.data}
      strategy={strategy}
      saved={saved.data?.config}
      set={set}
    />
  )
}

function BacktestForm({
  meta,
  strategy,
  saved,
  set: handedOver,
}: {
  meta: Meta
  strategy: StrategyMeta
  saved?: RunConfig
  set?: string
}) {
  const [form, setForm] = useState(() => initialForm(strategy, saved, handedOver))
  const [sent, setSent] = useState<Form | null>(null)
  const [mt5, setMt5] = useState<{ status?: Mt5Status; error?: string; busy?: boolean }>({})
  const { job, error, start, cancel } = useJob((id) => {
    window.location.hash = `#/runs/${id}`
  })
  const set = <K extends keyof Form>(key: K, value: Form[K]) => setForm((f) => ({ ...f, [key]: value }))
  const broker = meta.brokers.find((b) => b.id === form.broker) ?? meta.brokers[0]
  const firm = meta.prop_firms.find((f) => f.id === form.propFirm)
  const edited = Object.values(form.costs).reduce((n, v) => n + Object.keys(v).length, 0)

  const reach = form.source === 'yahoo' ? meta.yahoo_days[form.timeframe] : null
  const [now] = useState(() => Date.now())
  const reachStart = reach ? iso(new Date(now - reach * 86_400_000)) : null
  const years = (new Date(form.end).getTime() - new Date(form.start).getTime()) / (365.25 * 86_400_000)

  function submit() {
    const number = (v: string) => (v.trim() === '' ? Number.NaN : Number(v))
    const params = Object.fromEntries(
      strategy.params.map((p) => {
        const v = form.params[p.key]
        return [p.key, p.type === 'int' || p.type === 'float' ? number(String(v)) : v]
      }),
    )
    const costs = Object.fromEntries(
      Object.entries(form.costs)
        .filter(([market, values]) => form.markets.includes(market) && Object.keys(values).length)
        .map(([market, values]) => [
          market,
          Object.fromEntries(Object.entries(values).map(([k, v]) => [k, number(v)])),
        ]),
    )
    setSent(form)
    void start(() =>
      api.backtest({
        name: form.name.trim(),
        strategy: strategy.slug,
        params,
        source: form.source,
        timeframe: form.timeframe,
        markets: form.markets,
        start: form.start,
        end: form.end,
        capital: number(form.capital),
        broker: form.broker,
        costs,
        cost_scaling: form.costScaling,
        use_data_spread: form.source === 'mt5' && form.dataSpread,
        prop_firm: firm ? firm.id : null,
        prop_rules: form.rules,
      }),
    )
  }

  async function checkMt5() {
    setMt5({ busy: true })
    try {
      setMt5({ status: await api.mt5() })
    } catch (problem) {
      setMt5({ error: (problem as Error).message })
    }
  }

  return (
    <form
      className="panel backtest-form"
      onSubmit={(event) => {
        event.preventDefault()
        submit()
      }}
    >
      <header className="report-header">
        <p className="eyebrow">New backtest</p>
        <h2>{strategy.name}</h2>
        <p className="lede">{strategy.summary}</p>
        {meta.strategies.length > 1 && (
          <Field label="Strategy">
            <select
              value={strategy.slug}
              onChange={(e) => (window.location.hash = `#/backtest/${e.target.value}`)}
            >
              {meta.strategies.map((s) => (
                <option key={s.slug} value={s.slug}>
                  {s.name}
                </option>
              ))}
            </select>
          </Field>
        )}
      </header>

      <Section title="Markets and dates">
        <div className="checks" role="group" aria-label="Markets">
          {meta.markets.map((m) => (
            <label key={m.symbol} className="check">
              <input
                type="checkbox"
                checked={form.markets.includes(m.symbol)}
                onChange={(e) =>
                  set(
                    'markets',
                    e.target.checked
                      ? [...form.markets, m.symbol]
                      : form.markets.filter((x) => x !== m.symbol),
                  )
                }
              />
              {m.name}
            </label>
          ))}
        </div>
        <div className="fields">
          <Field label="Data source">
            <select value={form.source} onChange={(e) => set('source', e.target.value)}>
              {meta.sources.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Bar size">
            <select value={form.timeframe} onChange={(e) => set('timeframe', e.target.value)}>
              {strategy.timeframes.map((t) => (
                <option key={t} value={t}>
                  {t === '1d' ? 'Daily' : t}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Start">
            <input type="date" required value={form.start} max={form.end} onChange={(e) => set('start', e.target.value)} />
          </Field>
          <Field label="End">
            <input type="date" required value={form.end} min={form.start} onChange={(e) => set('end', e.target.value)} />
          </Field>
        </div>
        <div className="quick" role="group" aria-label="Quick date ranges">
          {(
            [
              ['6 months', 0.5],
              ['1 year', 1],
              ['2 years', 2],
              ['5 years', 5],
              [`Recommended (${span(strategy.default_years)})`, strategy.default_years],
            ] as [string, number][]
          ).map(([label, y]) => (
            <button key={label} type="button" onClick={() => set('start', yearsBack(form.end, y))}>
              {label}
            </button>
          ))}
        </div>
        {strategy.range_note && years < strategy.default_years * 0.5 && (
          <Notice level="medium">{strategy.range_note}</Notice>
        )}
        {reachStart && form.start < reachStart && (
          <Notice level="medium">
            Yahoo keeps {form.timeframe} bars back to about {reachStart}, so the test would start later than you chose.
            Use daily bars or MT5 for a longer test.
          </Notice>
        )}
        {form.source === 'mt5' && (
          <div className="mt5">
            <button type="button" onClick={checkMt5} disabled={mt5.busy}>
              {mt5.busy ? 'Connecting…' : 'Check the MT5 connection'}
            </button>
            {mt5.error && <Notice level="high">{mt5.error}</Notice>}
            {mt5.status && (
              <p>
                Connected to {mt5.status.company} ({mt5.status.server}).{' '}
                {meta.markets
                  .map((m) => `${m.name}: ${mt5.status?.symbols[m.symbol]?.broker_symbol ?? 'not offered'}`)
                  .join(', ')}
                .
              </p>
            )}
            <label className="check">
              <input type="checkbox" checked={form.dataSpread} onChange={(e) => set('dataSpread', e.target.checked)} />
              Use the spread MT5 recorded for each bar
            </label>
          </div>
        )}
      </Section>

      <Section title="Strategy settings">
        <div className="fields">
          {strategy.params
            .filter((p) => !p.show_when || form.params[p.show_when[0]] === p.show_when[1])
            .map((p) => (
              <ParamField
                key={p.key}
                param={p}
                value={form.params[p.key]}
                onChange={(v) => setForm((f) => ({ ...f, params: { ...f.params, [p.key]: v } }))}
              />
            ))}
        </div>
        <details>
          <summary>How the rules were made exact ({strategy.assumptions.length})</summary>
          <ul>
            {strategy.assumptions.map((a) => (
              <li key={a}>{a}</li>
            ))}
          </ul>
        </details>
      </Section>

      <Section title="Account and trading costs">
        <div className="fields">
          <Field label="Starting capital ($)">
            <input
              inputMode="decimal"
              required
              value={form.capital}
              onChange={(e) => set('capital', e.target.value)}
            />
          </Field>
          <Field label="Broker costs">
            <select
              value={form.broker}
              onChange={(e) => setForm((f) => ({ ...f, broker: e.target.value, costs: {} }))}
            >
              {meta.brokers.map((b) => (
                <option key={b.id} value={b.id}>
                  {b.name}
                </option>
              ))}
            </select>
          </Field>
          <Field
            label="Spread in earlier years"
            help="Scaling keeps today’s spread the same share of the price, so old Bitcoin prices are not charged today’s dollar spread."
          >
            <select
              value={form.costScaling}
              onChange={(e) => set('costScaling', e.target.value as Form['costScaling'])}
            >
              <option value="price">Scale with the price</option>
              <option value="fixed">Same amount always</option>
            </select>
          </Field>
        </div>
        <details>
          <summary>
            Costs per market: {broker.name}, {broker.account_type}
            {edited > 0 && ` · ${edited} edited`}
          </summary>
          <p>{broker.note}</p>
          <div className="table-scroll">
            <table className="cost-table">
              <thead>
                <tr>
                  <th>Market</th>
                  {COST_FIELDS.map(([key, label]) => (
                    <th key={key}>{label}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {meta.markets
                  .filter((m) => form.markets.includes(m.symbol))
                  .map((m) => {
                    const preset = broker.instruments[m.symbol]
                    return (
                      <tr key={m.symbol}>
                        <th scope="row">{m.name}</th>
                        {COST_FIELDS.map(([key, label]) => {
                          const own = form.costs[m.symbol]?.[key]
                          const guess = preset.estimated?.includes(key)
                          return (
                            <td key={key}>
                              <input
                                inputMode="decimal"
                                aria-label={`${m.name} ${label}`}
                                className={own !== undefined ? 'edited' : guess ? 'estimated' : ''}
                                title={guess ? 'Estimated: no published figure found' : undefined}
                                value={own ?? String(preset[key])}
                                onChange={(e) =>
                                  setForm((f) => {
                                    const row = { ...f.costs[m.symbol], [key]: e.target.value }
                                    if (e.target.value === String(preset[key])) delete row[key]
                                    return { ...f, costs: { ...f.costs, [m.symbol]: row } }
                                  })
                                }
                              />
                            </td>
                          )
                        })}
                      </tr>
                    )
                  })}
              </tbody>
            </table>
          </div>
          <p className="hint">
            Spread and slippage are in price units. Italic values are estimates. Checked {broker.checked}; compare them
            with your own account.
          </p>
          <Sources items={broker.sources} />
        </details>
      </Section>

      <Section title="Prop-firm rules (optional)">
        <div className="fields">
          <Field label="Challenge">
            <select
              value={form.propFirm}
              onChange={(e) => {
                const id = e.target.value
                const preset = meta.prop_firms.find((f) => f.id === id)
                setForm((f) => ({
                  ...f,
                  propFirm: id,
                  rules: preset ? preset.rules : id === 'custom' ? EMPTY_RULES : null,
                }))
              }}
            >
              <option value="">None</option>
              {meta.prop_firms.map((f) => (
                <option key={f.id} value={f.id}>
                  {f.firm}: {f.program}
                </option>
              ))}
              <option value="custom">My own rules</option>
            </select>
          </Field>
        </div>
        {form.rules && <RulesEditor rules={form.rules} onChange={(rules) => set('rules', rules)} />}
        {firm && (
          <details>
            <summary>What these rules leave out, and where they come from</summary>
            <p>{firm.note}</p>
            {firm.unverified.length > 0 && (
              <p>Not confirmed on an official page: {firm.unverified.join(', ').replaceAll('_', ' ')}.</p>
            )}
            <p className="hint">Checked {firm.checked}. Firms change rules often.</p>
            <Sources items={firm.sources} />
          </details>
        )}
      </Section>

      <footer className="run-bar">
        <Field label="Name this run (optional)">
          <input maxLength={120} value={form.name} onChange={(e) => set('name', e.target.value)} />
        </Field>
        {job ? (
          <JobProgress job={job} onCancel={cancel} />
        ) : (
          <button className="primary" type="submit" disabled={form.markets.length === 0}>
            Run backtest
          </button>
        )}
        {error && form === sent && <Notice level="high">{error}</Notice>}
        {form.markets.length === 0 && <Notice level="medium">Choose at least one market.</Notice>}
      </footer>
    </form>
  )
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="form-section">
      <h3>{title}</h3>
      {children}
    </section>
  )
}

function Field({ label, help, children }: { label: string; help?: string; children: ReactNode }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
      {help && <small>{help}</small>}
    </label>
  )
}

function ParamField({
  param,
  value,
  onChange,
}: {
  param: Param
  value: string | boolean
  onChange: (value: string | boolean) => void
}) {
  const changed = String(value) !== String(param.default)
  const help = [
    param.help,
    param.source === 'assumption' && 'Not stated in the video.',
    changed && `Default: ${param.choices.find(([v]) => v === param.default)?.[1] ?? String(param.default)}.`,
  ]
    .filter(Boolean)
    .join(' ')
  if (param.type === 'bool') {
    return (
      <div className="field">
        <label className="check">
          <input type="checkbox" checked={value === true} onChange={(e) => onChange(e.target.checked)} />
          {param.label}
        </label>
        <small>{help}</small>
      </div>
    )
  }
  return (
    <Field label={param.label} help={help}>
      {param.type === 'choice' ? (
        <select value={String(value)} onChange={(e) => onChange(e.target.value)}>
          {param.choices.map(([v, label]) => (
            <option key={v} value={v}>
              {label}
            </option>
          ))}
        </select>
      ) : param.type === 'time' ? (
        <input type="time" required value={String(value)} onChange={(e) => onChange(e.target.value)} />
      ) : (
        <input
          type="number"
          required
          min={param.min ?? undefined}
          max={param.max ?? undefined}
          step={param.type === 'int' ? 1 : 'any'}
          value={String(value)}
          onChange={(e) => onChange(e.target.value)}
        />
      )}
    </Field>
  )
}

function RulesEditor({ rules, onChange }: { rules: PropRules; onChange: (rules: PropRules) => void }) {
  const number = (key: keyof PropRules, label: string, step: number | 'any' = 'any') => (
    <Field label={label}>
      <input
        type="number"
        min={0}
        step={step}
        placeholder="No rule"
        value={rules[key] == null ? '' : String(rules[key])}
        onChange={(e) => onChange({ ...rules, [key]: e.target.value === '' ? null : Number(e.target.value) })}
      />
    </Field>
  )
  return (
    <div className="fields">
      {number('profit_target_pct', 'Profit target (%)')}
      {number('daily_loss_pct', 'Daily loss limit (%)')}
      <Field label="Daily limit measured from">
        <select
          value={rules.daily_loss_basis ?? 'start_balance'}
          onChange={(e) => onChange({ ...rules, daily_loss_basis: e.target.value as PropRules['daily_loss_basis'] })}
        >
          <option value="max_balance_equity">Higher of balance and equity</option>
          <option value="start_balance">Balance at the day’s start</option>
          <option value="initial">Fixed share of the first balance</option>
        </select>
      </Field>
      <Field label="At the daily limit">
        <select
          value={rules.daily_loss_action}
          onChange={(e) => onChange({ ...rules, daily_loss_action: e.target.value as 'fail' | 'pause' })}
        >
          <option value="fail">The account fails</option>
          <option value="pause">Trading pauses for the day</option>
        </select>
      </Field>
      {number('max_loss_pct', 'Maximum loss (%)')}
      <Field label="Maximum loss follows">
        <select
          value={rules.drawdown_type}
          onChange={(e) => onChange({ ...rules, drawdown_type: e.target.value as PropRules['drawdown_type'] })}
        >
          <option value="static">The starting balance (static)</option>
          <option value="trailing_eod">The highest end-of-day equity</option>
          <option value="trailing_intraday">The highest equity at any moment</option>
        </select>
      </Field>
      {number('floating_loss_pct', 'Open loss at any moment (%)')}
      {number('consistency_pct', 'Best day at most (% of profit)')}
      {number('min_days', 'Minimum trading days', 1)}
      {number('max_days', 'Time limit (calendar days)', 1)}
    </div>
  )
}
