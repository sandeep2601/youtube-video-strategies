import { useState } from 'react'
import { EngineOffline, api, type Brief, type PortfolioReport } from './api'
import { DrawdownChart, EquityChart } from './charts'
import { exitName, int, money, num, pct, price, rMultiple, tone, tradeTime } from './format'
import { useLoad } from './hooks'
import PropResult from './PropResult'
import { MonteCarloResult } from './RobustnessTabs'
import { Notice, OfflineNotice, Stat } from './ui'

const TABS = [
  ['overview', 'Overview'],
  ['together', 'How they fit together'],
  ['limits', 'Risk and limits'],
  ['montecarlo', 'Monte Carlo'],
  ['prop', 'Prop firm'],
  ['trades', 'Trades'],
] as const

/** One color per strategy, in the order they were added. */
const PALETTE = ['#1f5f4a', '#b08d57', '#3b5b8c', '#a4452c', '#7a5c99', '#4f9aa8', '#8a8f3c', '#c77b9b']
const PAGE = 200

export default function PortfolioReportPage({ id, tab }: { id: string; tab: string }) {
  const loaded = useLoad(() => api.portfolio(id), id)
  if (loaded.error) {
    return loaded.error instanceof EngineOffline ? (
      <OfflineNotice onRetry={loaded.reload} />
    ) : (
      <section className="empty-state">
        <h2>{loaded.error.message}</h2>
        <a href="#/portfolio">Back to portfolios</a>
      </section>
    )
  }
  if (!loaded.data) return <p className="loading">Loading the report…</p>
  return <View key={id} report={loaded.data} tab={tab} onChange={loaded.reload} />
}

function View({ report, tab, onChange }: { report: PortfolioReport; tab: string; onChange: () => void }) {
  const { summary: s, config: c } = report
  const serious = report.warnings.filter((w) => w.level !== 'info')

  async function rename() {
    const name = window.prompt('Name of this portfolio', report.name)?.trim()
    if (!name || name === report.name) return
    await api.renamePortfolio(report.id, name.slice(0, 120))
    onChange()
  }

  return (
    <article className="panel">
      <header className="report-header">
        <p className="eyebrow">Portfolio report</p>
        <h2>{report.name}</h2>
        <p className="lede">
          {report.sleeves.length} {report.sleeves.length === 1 ? 'strategy' : 'strategies'} in one account · {c.start} to {c.end} ·{' '}
          {money(c.capital)} start
        </p>
        <div className="actions">
          <a href="#/portfolio">New or saved portfolios</a>
          <button type="button" onClick={rename}>
            Rename
          </button>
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
            href={`#/portfolio/${report.id}/${key}`}
            className={tab === key ? 'active' : ''}
            aria-current={tab === key ? 'page' : undefined}
          >
            {label}
          </a>
        ))}
      </nav>

      {tab === 'overview' && <Overview report={report} />}
      {tab === 'together' && <Together report={report} />}
      {tab === 'limits' && <Risk report={report} />}
      {tab === 'montecarlo' && (
        <section className="section">
          {report.monte_carlo ? (
            <MonteCarloResult
              mc={report.monte_carlo}
              capital={c.capital}
              trades={report.trades.length}
              openLossRule={report.prop?.rules.floating_loss_pct != null}
            />
          ) : (
            <p>There are too few days or trades to simulate.</p>
          )}
        </section>
      )}
      {tab === 'prop' && (
        <PropResult
          prop={report.prop}
          start={c.start}
          empty="This portfolio has no prop-firm rules. Choose a challenge before running it to see whether it would have passed."
        />
      )}
      {tab === 'trades' && <Trades report={report} />}
    </article>
  )
}

function Overview({ report }: { report: PortfolioReport }) {
  const { equity, sleeves, separate, no_limits: free, summary: s, config } = report
  const infos = report.warnings.filter((w) => w.level === 'info')
  return (
    <section className="section">
      <h3>Equity</h3>
      <EquityChart
        curves={[
          { name: 'Together', days: equity.day, values: equity.equity, color: PALETTE[0] },
          { name: 'Separate accounts', days: equity.day, values: separate.equity, color: PALETTE[1] },
          ...(free ? [{ name: 'Together, without limits', days: equity.day, values: free.equity, color: PALETTE[2] }] : []),
        ]}
      />
      <h3>Drawdown</h3>
      <DrawdownChart days={equity.day} equity={equity.equity} capital={config.capital} />
      <p className="hint">
        Longest time below a previous peak: {int(s.max_drawdown_days)} days. Separate accounts give every strategy its own
        money and no limits; added up, they fell {pct(separate.max_drawdown_pct)} at most.
      </p>

      <h3>What each strategy added</h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Strategy</th>
              <th className="n">Share</th>
              <th className="n">Trades</th>
              <th className="n">Win rate</th>
              <th className="n">Average</th>
              <th className="n">Net profit</th>
              <th className="n">In its own account</th>
            </tr>
          </thead>
          <tbody>
            {sleeves.map((x) => (
              <tr key={x.run_id}>
                <td>
                  <a href={`#/runs/${x.run_id}`}>{x.name}</a>
                  <small className="sub">
                    {x.strategy_name} · {x.timeframe === '1d' ? 'daily' : x.timeframe} bars · {x.broker_name}
                  </small>
                </td>
                <td className="n">{num(x.share_pct, 1)}%</td>
                <td className="n">{int(x.trades)}</td>
                <td className="n">{pct(x.win_rate_pct)}</td>
                <td className={`n ${tone(x.expectancy_r)}`}>{rMultiple(x.expectancy_r)}</td>
                <td className={`n ${tone(x.net_profit)}`}>{money(x.net_profit)}</td>
                <td className={`n ${tone(x.alone.net_profit)}`}>{money(x.alone.net_profit)}</td>
              </tr>
            ))}
            <tr className="total">
              <td>Together</td>
              <td className="n">{num(sleeves.reduce((a, x) => a + x.share_pct, 0), 1)}%</td>
              <td className="n">{int(s.trades)}</td>
              <td className="n">{pct(s.win_rate_pct)}</td>
              <td className={`n ${tone(s.expectancy_r)}`}>{rMultiple(s.expectancy_r)}</td>
              <td className={`n ${tone(s.net_profit)}`}>{money(s.net_profit)}</td>
              <td className={`n ${tone(separate.net_profit)}`}>{money(separate.net_profit)}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <EquityChart
        height={280}
        curves={sleeves.map((x, i) => ({ name: x.name, days: equity.day, values: x.result, color: PALETTE[i] }))}
      />
      <p className="hint">Result of each strategy inside the shared account, with open trades at their current value.</p>

      <h3>How to read this</h3>
      <ul>
        <li>
          These reports were chosen after their results were known. That makes any combination of them look better than one
          chosen in advance.
        </li>
        <li>
          A loss in one strategy makes the others trade smaller, except those set to risk a share of the starting capital.
        </li>
        <li>
          In its own account, a winning strategy keeps its profit and trades bigger. Here its profit is shared with the others,
          so the two columns differ even without limits.
        </li>
        <li>When two trades compete for the last of a limit at the same moment, the strategy listed first gets it.</li>
        {infos.map((w) => (
          <li key={w.text}>{w.text}</li>
        ))}
      </ul>
    </section>
  )
}

const shade = (v: number | null) =>
  v == null ? undefined : { background: v >= 0 ? `rgba(164,69,44,${v * 0.55})` : `rgba(47,125,79,${-v * 0.55})` }

function Together({ report }: { report: PortfolioReport }) {
  const { sleeves, correlation: c, fall } = report
  return (
    <section className="section">
      <h3>Do they win and lose at the same time?</h3>
      {c ? (
        <>
          <p>
            1 means two strategies always move together, 0 means they are unrelated and −1 means one wins when the other
            loses. Low numbers spread the risk.
          </p>
          <div className="table-scroll">
            <table className="matrix">
              <thead>
                <tr>
                  <th />
                  {sleeves.map((x, i) => (
                    <th key={x.run_id} className="n" title={x.name}>
                      {i + 1}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {sleeves.map((x, a) => (
                  <tr key={x.run_id}>
                    <th scope="row">
                      {a + 1}. {x.name}
                    </th>
                    {sleeves.map((y, b) => (
                      <td key={y.run_id} className="n" style={a === b ? undefined : shade(c.matrix[a][b])}>
                        {a === b ? '' : num(c.matrix[a][b])}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="hint">
            Measured on results of {int(c.weeks)} weeks. Values between −{num(c.noise)} and {num(c.noise)} cannot be told apart
            from 0. In a market shock, strategies often move together more than this.
          </p>
        </>
      ) : (
        <p>This needs at least two strategies and 20 weeks.</p>
      )}

      {fall && (
        <>
          <h3>The deepest fall</h3>
          <p>
            From {fall.from} to {fall.to} the account lost {money(-fall.amount)}, {pct(fall.pct)} from its peak.
          </p>
          <table className="narrow">
            <tbody>
              {sleeves.map((x, i) => (
                <tr key={x.run_id}>
                  <td>{x.name}</td>
                  <td className={`n ${tone(fall.by[i])}`}>{money(fall.by[i])}</td>
                </tr>
              ))}
              <tr className="total">
                <td>Account</td>
                <td className={`n ${tone(fall.amount)}`}>{money(fall.amount)}</td>
              </tr>
            </tbody>
          </table>
        </>
      )}
    </section>
  )
}

const COMPARE: [string, (b: Brief) => string][] = [
  ['Net profit', (b) => money(b.net_profit)],
  ['Maximum drawdown', (b) => pct(b.max_drawdown_pct)],
  ['Sharpe ratio', (b) => num(b.sharpe)],
  ['Trades', (b) => int(b.trades)],
]

function Risk({ report }: { report: PortfolioReport }) {
  const { peaks, equity, config, stats, sleeves, no_limits: free, summary } = report
  const top = (v: number[]) => v.reduce((a, b) => Math.max(a, b), 0)
  const rows = (
    [
      ['Open risk, all trades', config.limits.max_open_risk_pct, '%', 'RISK'],
      ['Open risk, one kind of market', config.limits.max_class_risk_pct, '%', 'CLASS'],
      ['Open trades', config.limits.max_open_trades, '', 'TRADES'],
      ['Open trades in one market', config.limits.max_per_market, '', 'MARKET'],
    ] as [string, number | null, string, string][]
  ).filter(([, limit]) => limit != null)
  const together = { ...summary, trades: report.trades.length } as unknown as Brief
  return (
    <section className="section">
      <div className="stat-grid four">
        <Stat label="Highest open risk" value={pct(top(peaks.risk_pct))} />
        <Stat label="Highest margin in use" value={pct(top(peaks.margin_pct), 0)} />
        <Stat label="Most trades open at once" value={int(top(peaks.open))} />
        <Stat label="Days stopped by the daily loss" value={config.limits.daily_stop_pct == null ? '–' : int(stats.daily_stops ?? 0)} />
      </div>
      <h3>Highest open risk of each day</h3>
      <EquityChart percent height={240} curves={[{ name: 'Open risk, % of equity', days: equity.day, values: peaks.risk_pct, color: PALETTE[3] }]} />
      <p className="hint">
        Open risk is what the open trades would lose from their entries if every current stop were hit. Trades without a stop
        are not in it.
      </p>

      {free && (
        <>
          <h3>Did the limits help?</h3>
          <table className="narrow">
            <thead>
              <tr>
                <th>Measure</th>
                <th className="n">With limits</th>
                <th className="n">Without</th>
              </tr>
            </thead>
            <tbody>
              {COMPARE.map(([label, show]) => (
                <tr key={label}>
                  <td>{label}</td>
                  <td className="n">{show(together)}</td>
                  <td className="n">{show(free)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
      {rows.length > 0 && (
        <>
          <h3>What each limit did</h3>
          <table>
            <thead>
              <tr>
                <th>Limit</th>
                <th className="n">Set to</th>
                <th className="n">Trades made smaller</th>
                <th className="n">Orders refused</th>
              </tr>
            </thead>
            <tbody>
              {rows.map(([label, limit, unit, key]) => (
                <tr key={key}>
                  <td>{label}</td>
                  <td className="n">
                    {limit}
                    {unit}
                  </td>
                  <td className="n">{int(stats[`CUT_${key}`] ?? 0)}</td>
                  <td className="n">{int(stats[`REFUSED_${key}`] ?? 0)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
      <h3>Orders that did not go through</h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Strategy</th>
              <th className="n">Made smaller by a limit</th>
              <th className="n">Refused by a limit</th>
              <th className="n">Too little margin</th>
              <th className="n">Below the minimum lot</th>
            </tr>
          </thead>
          <tbody>
            {sleeves.map((x) => (
              <tr key={x.run_id}>
                <td>{x.name}</td>
                <td className="n">{int(x.cut)}</td>
                <td className="n">{int(x.refused)}</td>
                <td className="n">{int(x.margin_refused)}</td>
                <td className="n">{int(x.too_small)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="hint">A strategy that places the same order again every day is counted every time it is refused.</p>
    </section>
  )
}

function Trades({ report }: { report: PortfolioReport }) {
  const [only, setOnly] = useState<number | null>(null)
  const [shown, setShown] = useState(PAGE)
  const rows = report.trades.filter((t) => only === null || t.sleeve === only).reverse()
  const choose = (value: number | null) => {
    setOnly(value)
    setShown(PAGE)
  }
  return (
    <section className="section">
      <label className="field">
        <span>Strategy</span>
        <select value={only ?? ''} onChange={(e) => choose(e.target.value === '' ? null : Number(e.target.value))}>
          <option value="">All strategies</option>
          {report.sleeves.map((x, i) => (
            <option key={x.run_id} value={i}>
              {x.name}
            </option>
          ))}
        </select>
      </label>
      {rows.length === 0 ? (
        <p>No trades.</p>
      ) : (
        <div className="table-scroll">
          <table className="trades">
            <thead>
              <tr>
                <th>#</th>
                <th>Strategy</th>
                <th>Market</th>
                <th>Side</th>
                <th className="n">Entered</th>
                <th className="n">Entry price</th>
                <th className="n">Exited</th>
                <th className="n">Exit price</th>
                <th>Exit</th>
                <th className="n">Lots</th>
                <th className="n">Net profit</th>
                <th className="n">R</th>
              </tr>
            </thead>
            <tbody>
              {rows.slice(0, shown).map((t) => {
                const s = report.sleeves[t.sleeve]
                return (
                  <tr key={t.id}>
                    <td>{t.id}</td>
                    <td>{s.strategy_name}</td>
                    <td>{t.symbol}</td>
                    <td>{t.side > 0 ? 'Long' : 'Short'}</td>
                    <td className="n">{tradeTime(t.entry_ts, s.timeframe)}</td>
                    <td className="n">{price(t.entry_price)}</td>
                    <td className="n">{tradeTime(t.exit_ts, s.timeframe)}</td>
                    <td className="n">{price(t.exit_price)}</td>
                    <td>{exitName(t.exit_reason)}</td>
                    <td className="n">{t.lots.toLocaleString('en-US')}</td>
                    <td className={`n ${tone(t.net)}`}>{money(t.net)}</td>
                    <td className={`n ${tone(t.r)}`}>{rMultiple(t.r)}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
      <p className="hint">
        Newest first, {int(Math.min(shown, rows.length))} of {int(rows.length)}. Intraday times are New York.
      </p>
      {shown < rows.length && (
        <button type="button" onClick={() => setShown(shown + PAGE)}>
          Show {PAGE} more
        </button>
      )}
    </section>
  )
}
