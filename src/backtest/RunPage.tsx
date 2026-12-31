import { useMemo, useState } from 'react'
import { COST_FIELDS, EngineOffline, api, type Report, type Trade } from './api'
import { DrawdownChart, EquityChart, PriceChart } from './charts'
import { exitName, int, money, num, pct, price, rMultiple, setupName, tone, tradeTime } from './format'
import { useJob, useLoad } from './hooks'
import { MonteCarloTab, WalkForwardTab } from './RobustnessTabs'
import { Notice, OfflineNotice, Stat } from './ui'

const TABS = [
  ['overview', 'Overview'],
  ['trades', 'Trades'],
  ['montecarlo', 'Monte Carlo'],
  ['walkforward', 'Walk-forward'],
  ['prop', 'Prop firm'],
  ['setup', 'Setup and data'],
] as const

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

export default function RunPage({ id, tab }: { id: string; tab: string }) {
  const run = useLoad(() => api.run(id), id)
  if (run.error) {
    return run.error instanceof EngineOffline ? (
      <OfflineNotice onRetry={run.reload} />
    ) : (
      <section className="empty-state">
        <h2>{run.error.message}</h2>
        <a href="#/runs">Back to saved runs</a>
      </section>
    )
  }
  if (!run.data) return <p className="loading">Loading the report…</p>
  return <RunReport key={id} report={run.data} tab={tab} onChange={run.reload} />
}

function RunReport({ report, tab, onChange }: { report: Report; tab: string; onChange: () => void }) {
  const { summary: s, config: c } = report
  const names = useMemo(() => marketNames(report), [report])
  const walk = useJob(onChange) // kept here so changing tabs does not lose sight of a running job
  const serious = report.warnings.filter((w) => w.level !== 'info')
  const infos = report.warnings.filter((w) => w.level === 'info')

  async function rename() {
    const name = window.prompt('Name of this run', report.name)?.trim()
    if (!name || name === report.name) return
    await api.rename(report.id, name.slice(0, 120))
    onChange()
  }

  return (
    <article className="panel">
      <header className="report-header">
        <p className="eyebrow">Backtest report</p>
        <h2>{report.name}</h2>
        <p className="lede">
          {report.strategy.name} · {c.start} to {c.end} · {c.timeframe === '1d' ? 'daily' : c.timeframe} bars from{' '}
          {report.source_name} · {money(c.capital)} start · {report.broker_name} costs
        </p>
        <div className="actions">
          <a className="primary" href={`#/backtest/${c.strategy}?from=${report.id}`}>
            Run again with changes
          </a>
          <a href={`#/optimize/${report.id}`}>Optimize</a>
          <button type="button" onClick={rename}>
            Rename
          </button>
          <a href={api.exportUrl(report.id, 'html')} download>
            HTML
          </a>
          <a href={api.exportUrl(report.id, 'xlsx')} download>
            Excel
          </a>
          <a href={api.exportUrl(report.id, 'csv')} download>
            Trades CSV
          </a>
        </div>
      </header>

      <div className="stat-grid four">
        <Stat label="Net profit" value={money(s.net_profit)} tone={tone(s.net_profit)} />
        {s.cagr_pct == null ? (
          <Stat label="Total return" value={pct(s.return_pct)} tone={tone(s.return_pct)} />
        ) : (
          <Stat label="Return a year" value={pct(s.cagr_pct)} tone={tone(s.cagr_pct)} />
        )}
        <Stat label="Maximum drawdown" value={pct(s.max_drawdown_pct)} />
        <Stat label="Profit factor" value={num(s.profit_factor)} />
        <Stat label="Trades" value={int(s.trades)} />
        <Stat label="Win rate" value={pct(s.win_rate_pct)} />
        {s.expectancy_r == null ? (
          <Stat label="Average result per trade" value={money(s.expectancy)} tone={tone(s.expectancy)} />
        ) : (
          <Stat label="Average result per trade" value={rMultiple(s.expectancy_r)} tone={tone(s.expectancy_r)} />
        )}
        <Stat label="Sharpe ratio" value={num(s.sharpe)} />
      </div>

      {serious.map((w) => (
        <Notice key={w.text} level={w.level}>
          {w.text}
        </Notice>
      ))}

      <nav className="section-tabs" aria-label="Report sections">
        {TABS.map(([key, label]) => (
          <a
            key={key}
            href={`#/runs/${report.id}/${key}`}
            className={tab === key ? 'active' : ''}
            aria-current={tab === key ? 'page' : undefined}
          >
            {label}
          </a>
        ))}
      </nav>

      {tab === 'overview' && <Overview report={report} names={names} infos={infos.map((w) => w.text)} />}
      {tab === 'trades' && <Trades report={report} names={names} />}
      {tab === 'montecarlo' && <MonteCarloTab report={report} onDone={onChange} />}
      {tab === 'walkforward' && <WalkForwardTab report={report} run={walk} />}
      {tab === 'prop' && <PropTab report={report} />}
      {tab === 'setup' && <Setup report={report} names={names} />}
    </article>
  )
}

const MARKET_NAMES: Record<string, string> = {
  US500: 'S&P 500',
  USTEC: 'Nasdaq 100',
  XAUUSD: 'Gold',
  XAGUSD: 'Silver',
  BTCUSD: 'Bitcoin',
  ETHUSD: 'Ethereum',
}
const marketNames = (report: Report) =>
  Object.fromEntries(report.config.markets.map((m) => [m, MARKET_NAMES[m] ?? m]))

function Overview({ report, names, infos }: { report: Report; names: Record<string, string>; infos: string[] }) {
  const { summary: s, equity, config } = report
  const wide = Math.max(...equity.equity) / Math.max(1, Math.min(...equity.equity)) > 8
  const [log, setLog] = useState(wide)
  const bench = report.strategy.benchmark
  const videoNumbers = bench && (config.params.mode === 'day_trading' ? bench.day_trading : bench.metrics)
  return (
    <section className="section">
      <div className="heading-row">
        <h3>Equity</h3>
        <label className="check">
          <input type="checkbox" checked={log} onChange={(e) => setLog(e.target.checked)} />
          Log scale
        </label>
      </div>
      <EquityChart
        log={log}
        curves={[
          { name: 'Strategy', days: equity.day, values: equity.equity, color: '#1f5f4a' },
          { name: 'Buy and hold the same markets, no costs', days: equity.day, values: report.benchmark, color: '#b08d57' },
        ]}
      />
      <h3>Drawdown</h3>
      <DrawdownChart days={equity.day} equity={equity.equity} capital={config.capital} />
      <p className="hint">
        Longest time below a previous peak: {int(s.max_drawdown_days)} days. Counting prices inside each bar, the
        deepest drawdown was {pct(s.max_intraday_drawdown_pct)}.
      </p>

      {videoNumbers && (
        <>
          <h3>Compared with the video</h3>
          <table>
            <thead>
              <tr>
                <th>Measure</th>
                <th className="n">This run</th>
                <th className="n">Video</th>
              </tr>
            </thead>
            <tbody>
              {(
                [
                  ['cagr_pct', 'Return a year', pct],
                  ['max_drawdown_pct', 'Maximum drawdown', pct],
                  ['profit_factor', 'Profit factor', num],
                  ['sharpe', 'Sharpe ratio', num],
                  ['trades', 'Trades', int],
                  ['win_rate_pct', 'Win rate', pct],
                ] as [string, string, (v: number | null) => string][]
              )
                .filter(([key]) => videoNumbers[key] != null)
                .map(([key, label, show]) => (
                  <tr key={key}>
                    <td>{label}</td>
                    <td className="n">{show(s[key])}</td>
                    <td className="n">{show(videoNumbers[key])}</td>
                  </tr>
                ))}
            </tbody>
          </table>
          <p className="hint">
            {bench.label}. {bench.note}
          </p>
        </>
      )}

      <h3>Monthly returns</h3>
      <MonthlyTable report={report} />

      <h3>By market</h3>
      <GroupTable rows={s.by_market.map((g) => ({ ...g, label: names[g.market] ?? g.market }))} first="Market" />
      {s.by_setup && s.by_setup.length > 0 && (
        <>
          <h3>By setup</h3>
          <GroupTable rows={s.by_setup.map((g) => ({ ...g, label: setupName(g.setup) }))} first="Setup" />
        </>
      )}
      <h3>By exit</h3>
      <GroupTable rows={s.by_exit.map((g) => ({ ...g, label: exitName(g.reason) }))} first="Exit" />

      <h3>Where the money went</h3>
      <table className="narrow">
        <tbody>
          {(
            [
              ['Price profit before costs', s.price_profit],
              ['Spread', -(s.spread ?? 0)],
              ['Slippage', -(s.slippage ?? 0)],
              ['Commission', -(s.commission ?? 0)],
              ['Overnight financing', s.swap],
              ['Net profit', s.net_profit],
            ] as [string, number | null][]
          ).map(([label, value]) => (
            <tr key={label} className={label === 'Net profit' ? 'total' : ''}>
              <td>{label}</td>
              <td className={`n ${tone(value)}`}>{money(value)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {infos.length > 0 && (
        <>
          <h3>Good to know</h3>
          <ul>
            {infos.map((text) => (
              <li key={text}>{text}</li>
            ))}
          </ul>
        </>
      )}
    </section>
  )
}

function MonthlyTable({ report }: { report: Report }) {
  const { monthly, yearly } = report.summary
  const by = new Map(monthly.map((m) => [`${m.year}-${m.month}`, m.return_pct]))
  const shade = (v: number | undefined) => {
    if (v === undefined) return undefined
    const strength = Math.min(0.55, Math.abs(v) / 25)
    return { background: v >= 0 ? `rgba(47,125,79,${strength})` : `rgba(164,69,44,${strength})` }
  }
  return (
    <div className="table-scroll">
      <table className="months">
        <thead>
          <tr>
            <th>Year</th>
            {MONTHS.map((m) => (
              <th key={m} className="n">
                {m}
              </th>
            ))}
            <th className="n">Year</th>
          </tr>
        </thead>
        <tbody>
          {yearly.map((y) => (
            <tr key={y.year}>
              <th scope="row">{y.year}</th>
              {MONTHS.map((m, i) => {
                const v = by.get(`${y.year}-${i + 1}`)
                return (
                  <td key={m} className="n" style={shade(v)}>
                    {v === undefined ? '' : num(v, 1)}
                  </td>
                )
              })}
              <td className={`n strong ${tone(y.return_pct)}`}>{num(y.return_pct, 1)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

type GroupRow = Omit<Report['summary']['by_market'][number], 'market'> & { label: string }

function GroupTable({ rows, first }: { rows: GroupRow[]; first: string }) {
  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            <th>{first}</th>
            <th className="n">Trades</th>
            <th className="n">Win rate</th>
            <th className="n">Net profit</th>
            <th className="n">Profit factor</th>
            <th className="n">Average</th>
            <th className="n">Days held</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((g) => (
            <tr key={g.label}>
              <td>{g.label}</td>
              <td className="n">{int(g.trades)}</td>
              <td className="n">{pct(g.win_rate_pct)}</td>
              <td className={`n ${tone(g.net_profit)}`}>{money(g.net_profit)}</td>
              <td className="n">{num(g.profit_factor)}</td>
              <td className={`n ${tone(g.expectancy_r)}`}>{rMultiple(g.expectancy_r)}</td>
              <td className="n">{num(g.avg_days_held, 0)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function Trades({ report, names }: { report: Report; names: Record<string, string> }) {
  const [market, setMarket] = useState(report.config.markets[0])
  const [focus, setFocus] = useState<number | null>(null)
  const [sort, setSort] = useState<{ key: keyof Trade; down: boolean }>({ key: 'entry_ts', down: true })
  const whole = useLoad(() => api.chart(report.id, market), `${report.id}-${market}`)
  // a long intraday run is drawn with daily bars, so a chosen trade gets its own chart with the run's real bars
  const zoomed = focus !== null && whole.data !== undefined && whole.data?.timeframe !== report.config.timeframe
  const close = useLoad(
    () => (zoomed ? api.tradeChart(report.id, focus) : Promise.resolve(null)),
    `${report.id}-${zoomed ? focus : ''}`,
  )
  const chart = zoomed ? close : whole
  const setups = (report.summary.by_setup?.length ?? 0) > 0
  const rows = useMemo(() => {
    const list = report.trades.filter((t) => t.symbol === market)
    const value = (t: Trade) => Number(t[sort.key] ?? 0)
    return list.sort((a, b) => (value(a) - value(b)) * (sort.down ? -1 : 1))
  }, [report.trades, market, sort])

  const header = (key: keyof Trade, label: string) => (
    <th className="n" aria-sort={sort.key === key ? (sort.down ? 'descending' : 'ascending') : undefined}>
      <button
        type="button"
        className="sort"
        onClick={() => setSort((s) => ({ key, down: s.key === key ? !s.down : true }))}
      >
        {label}
        {sort.key === key ? (sort.down ? ' ↓' : ' ↑') : ''}
      </button>
    </th>
  )

  return (
    <section className="section">
      <div className="section-tabs small" role="group" aria-label="Market">
        {report.config.markets.map((m) => (
          <button
            key={m}
            type="button"
            className={m === market ? 'active' : ''}
            aria-pressed={m === market}
            onClick={() => {
              setMarket(m)
              setFocus(null)
            }}
          >
            {names[m]}
          </button>
        ))}
      </div>
      {chart.error && <Notice level="high">{chart.error.message}</Notice>}
      {chart.data ? (
        <PriceChart data={chart.data} focus={focus} />
      ) : (
        <div className="price-chart loading">Loading the chart…</div>
      )}
      <p className="hint">
        Select a trade to find it on the chart.
        {whole.data && whole.data.timeframe !== report.config.timeframe &&
          ` The full test is drawn with daily bars; a selected trade shows its own ${report.config.timeframe} bars.`}
        {report.config.timeframe !== '1d' && ' Times are New York.'}{' '}
        {zoomed && (
          <button type="button" className="sort" onClick={() => setFocus(null)}>
            Show the full test
          </button>
        )}
      </p>
      {rows.length === 0 ? (
        <p>No trades in this market.</p>
      ) : (
        <div className="table-scroll">
          <table className="trades">
            <thead>
              <tr>
                <th>#</th>
                <th>Side</th>
                {setups && <th>Setup</th>}
                {header('entry_ts', 'Entered')}
                <th className="n">Entry price</th>
                {header('exit_ts', 'Exited')}
                <th className="n">Exit price</th>
                <th>Exit</th>
                <th className="n">Lots</th>
                {header('swap', 'Financing')}
                {header('net', 'Net profit')}
                {header('r', 'R')}
              </tr>
            </thead>
            <tbody>
              {rows.map((t) => (
                <tr key={t.id} className={focus === t.id ? 'selected' : ''}>
                  <td>
                    <button type="button" className="sort" onClick={() => setFocus(t.id)} aria-label={`Show trade ${t.id} on the chart`}>
                      {t.id}
                    </button>
                  </td>
                  <td>{t.side > 0 ? 'Long' : 'Short'}</td>
                  {setups && <td>{setupName(t.setup ?? '')}</td>}
                  <td className="n">{tradeTime(t.entry_ts, report.config.timeframe)}</td>
                  <td className="n">{price(t.entry_price)}</td>
                  <td className="n">{tradeTime(t.exit_ts, report.config.timeframe)}</td>
                  <td className="n">{price(t.exit_price)}</td>
                  <td>
                    {exitName(t.exit_reason)}
                    {t.gap && <small className="sub">filled at a gap</small>}
                    {t.ambiguous && <small className="sub">worse case used</small>}
                  </td>
                  <td className="n">{t.lots.toLocaleString('en-US')}</td>
                  <td className="n">{money(t.swap)}</td>
                  <td className={`n ${tone(t.net)}`}>{money(t.net)}</td>
                  <td className={`n ${tone(t.r)}`}>{rMultiple(t.r)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}

function PropTab({ report }: { report: Report }) {
  const p = report.prop
  if (!p) {
    return (
      <section className="section">
        <p>
          This run has no prop-firm rules. Use “Run again with changes” and choose a challenge to see whether it would
          have passed.
        </p>
      </section>
    )
  }
  const { check: c, rolling: r } = p
  const verdict = { passed: 'Passed', failed: 'Failed', open: 'Undecided' }[c.result]
  return (
    <section className="section">
      <h3>{p.firm ? `${p.firm.firm}: ${p.firm.program}` : 'My own rules'}</h3>
      <div className="stat-grid four">
        <Stat label={c.day ? `Started ${report.config.start}, decided ${c.day}` : 'Started on the first day'} value={verdict} tone={c.result === 'passed' ? 'gain' : c.result === 'failed' ? 'loss' : ''} />
        <Stat label="Passed, starting every month" value={r.pass_pct == null ? '–' : pct(r.pass_pct, 0)} />
        <Stat label="Typical trading days to pass" value={int(r.median_days_to_pass)} />
        <Stat label="Worst single day in that attempt" value={pct(c.worst_daily_loss_pct)} />
      </div>
      {c.reason && <Notice level="high">The first attempt broke the {c.reason} after {c.days} trading days.</Notice>}
      {c.overnight_days > 0 && (
        <Notice level="high">
          These rules forbid overnight positions, and the strategy held one on {c.overnight_days} days. The firm would
          have closed them.
          {report.strategy.params.some((x) => x.key === 'mode') &&
            ' Use the “Flat at the daily close” version for this challenge.'}
        </Notice>
      )}
      {c.paused_days > 0 && (
        <Notice level="medium">
          The daily limit was reached on {c.paused_days} days. The firm would have paused trading then; the backtest kept going.
        </Notice>
      )}
      {p.rules.floating_loss_pct != null && c.worst_open_loss_pct != null && (
        <p>
          All open positions together may lose at most {pct(p.rules.floating_loss_pct)} of the account. The deepest open
          loss in the first attempt was {pct(c.worst_open_loss_pct)}.
        </p>
      )}
      <p>
        One start date says little, so the same challenge was started on the first trading day of each month:{' '}
        {r.passed} of {r.starts} passed, {r.failed} failed and {r.open} were still undecided at the end of the data.
      </p>
      <div className="starts" role="img" aria-label={`${r.passed} passed, ${r.failed} failed, ${r.open} undecided`}>
        {r.rows.map((row) => (
          <i key={row.start} className={row.result} title={`${row.start}: ${row.result}${row.reason ? `, ${row.reason}` : ''}, ${row.days} trading days`} />
        ))}
      </div>
      <p className="hint">Each block is one monthly start, oldest first. Green passed, red failed, grey undecided.</p>
      {p.firm && (
        <>
          <h3>Rules this check leaves out</h3>
          <p>{p.firm.note}</p>
        </>
      )}
    </section>
  )
}

function Setup({ report, names }: { report: Report; names: Record<string, string> }) {
  const { strategy, config, instruments } = report
  return (
    <section className="section">
      <h3>Strategy settings</h3>
      <table>
        <tbody>
          {strategy.params.map((p) => (
            <tr key={p.key}>
              <th scope="row">{p.label}</th>
              <td>
                {p.choices.find(([v]) => v === config.params[p.key])?.[1] ??
                  (typeof config.params[p.key] === 'boolean' ? (config.params[p.key] ? 'Yes' : 'No') : String(config.params[p.key]))}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <h3>How the rules were made exact</h3>
      <ul>
        {strategy.assumptions.map((a) => (
          <li key={a}>{a}</li>
        ))}
      </ul>
      <h3>Costs used</h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Market</th>
              {COST_FIELDS.map(([key, label]) => (
                <th key={key} className="n">
                  {label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {Object.entries(instruments).map(([m, i]) => (
              <tr key={m}>
                <th scope="row">{names[m]}</th>
                {COST_FIELDS.map(([key]) => (
                  <td key={key} className="n">
                    {i[key]}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="hint">
        {config.cost_scaling === 'price'
          ? 'Spread and slippage are today’s values and scale with the price in earlier years.'
          : 'Spread and slippage are the same amount in every year.'}
      </p>
      <h3>Data</h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Market</th>
              <th>Source symbol</th>
              <th className="n">Bars</th>
              <th>Covers</th>
              <th className="n">Weekdays without data</th>
              <th className="n">Large jumps</th>
              <th>Note</th>
            </tr>
          </thead>
          <tbody>
            {report.data.map((d) => (
              <tr key={d.symbol}>
                <th scope="row">{names[d.symbol]}</th>
                <td>{d.ticker}</td>
                <td className="n">{int(d.bars)}</td>
                <td>
                  {d.first_day} to {d.last_day}
                </td>
                <td className="n">
                  {int(d.missing_days)} ({pct(d.missing_pct)})
                </td>
                <td className="n">{int(d.jumps)}</td>
                <td>{d.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="hint">Exchange holidays count as weekdays without data. The bars used are saved with this run.</p>
    </section>
  )
}
