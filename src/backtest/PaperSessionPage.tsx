import { useState } from 'react'
import { EngineOffline, api, type PaperSession, type PaperSleeve, type PaperView } from './api'
import { EquityChart } from './charts'
import { exitName, int, money, newYorkDays, num, pct, price, rMultiple, setupName, tone, tradeTime } from './format'
import { useLive } from './hooks'
import { PAPER_STATUS } from './paper'
import { Notice, OfflineNotice, Stat } from './ui'

const PAGE = 100

const side = (v: number) => (v > 0 ? 'Long' : 'Short')
const clock = (ns: number) => tradeTime(ns, '1m')
const average = (v: number | null, unit: string) => (unit === 'R' ? rMultiple(v) : pct(v, 2))

export default function PaperSessionPage({ id }: { id: string }) {
  const loaded = useLive(() => api.paperSession(id), id, 5000)
  if (loaded.error) {
    return loaded.error instanceof EngineOffline ? (
      <OfflineNotice onRetry={loaded.reload} />
    ) : (
      <section className="empty-state">
        <h2>{loaded.error.message}</h2>
        <a href="#/paper">Back to paper trading</a>
      </section>
    )
  }
  if (!loaded.data) return <p className="loading">Loading the session…</p>
  return <Session key={id} session={loaded.data} onChange={loaded.reload} />
}

function Session({ session: s, onChange }: { session: PaperSession; onChange: () => void }) {
  const [problem, setProblem] = useState<string | null>(null)
  const v = s.view
  const running = s.status === 'running'

  async function act(work: () => Promise<unknown>, then: () => void = onChange) {
    setProblem(null)
    try {
      await work()
      then()
    } catch (error) {
      setProblem((error as Error).message)
    }
  }
  const rename = () => {
    const name = window.prompt('Name of this session', s.name)?.trim()
    if (name && name !== s.name) void act(() => api.renamePaper(s.id, name.slice(0, 120)))
  }
  const stop = () => {
    if (window.confirm('Stop this session? Open paper trades are closed at the latest price, and it cannot be continued.'))
      void act(() => api.stopPaper(s.id))
  }
  const remove = () => {
    if (window.confirm(`Delete “${s.name}”? Its record cannot be recovered.`))
      void act(
        () => api.removePaper(s.id),
        () => {
          window.location.hash = '#/paper'
        },
      )
  }

  return (
    <article className="panel">
      <header className="report-header">
        <p className="eyebrow">Paper trading · {PAPER_STATUS[s.status]}</p>
        <h2>{s.name}</h2>
        <p className="lede">
          Started {clock(s.opened)} New York with {money(s.capital)} · {s.setup.broker_name} costs, live spreads · no orders are
          placed
        </p>
        <div className="actions">
          <a href="#/paper">All sessions</a>
          <button type="button" onClick={rename}>
            Rename
          </button>
          {running ? (
            <button type="button" onClick={stop}>
              Stop
            </button>
          ) : (
            <button type="button" onClick={remove}>
              Delete
            </button>
          )}
        </div>
      </header>

      {problem && <Notice level="high">{problem}</Notice>}
      {v?.ended && <Notice level="high">{v.ended}</Notice>}
      {(running || s.status === 'stopping') && s.message && <Notice level="medium">{s.message}</Notice>}
      {s.setup.warnings
        .filter(([level]) => level !== 'info')
        .map(([level, text]) => (
          <Notice key={text} level={level}>
            {text}
          </Notice>
        ))}

      {v?.equity == null ? (
        <p className="loading">{s.message ? 'Nothing recorded yet.' : 'Reading the first prices…'}</p>
      ) : (
        <Account session={s} v={v as PaperView} running={running} />
      )}
    </article>
  )
}

function Account({ session: s, v, running }: { session: PaperSession; v: PaperView; running: boolean }) {
  const total = v.equity - v.capital
  const open = v.positions.reduce((a, p) => a + p.open_result, 0)
  const many = v.sleeves.length > 1
  const frame = (n: number) => v.sleeves[n].timeframe
  return (
    <>
      <div className="stat-grid four">
        <Stat label="Account value" value={money(v.equity)} />
        <Stat label="Since the start" value={money(total)} tone={tone(total)} />
        <Stat label="This trading day" value={money(v.equity - v.day_start)} tone={tone(v.equity - v.day_start)} />
        <Stat label="Open trades" value={v.positions.length ? money(open) : 'None'} tone={tone(open)} />
      </div>
      {running && <Prices v={v} />}

      <section className="section">
        {running && (
          <>
            <h3>Open trades</h3>
            {v.positions.length === 0 ? (
              <p>No trade is open.</p>
            ) : (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      {many && <th>Strategy</th>}
                      <th>Market</th>
                      <th>Side</th>
                      <th className="n">Lots</th>
                      <th className="n">Entered</th>
                      <th className="n">Entry price</th>
                      <th className="n">Price now</th>
                      <th className="n">Stop</th>
                      <th className="n">Target</th>
                      <th className="n">Result now</th>
                    </tr>
                  </thead>
                  <tbody>
                    {v.positions.map((p) => (
                      <tr key={p.trade}>
                        {many && <td>{v.sleeves[p.sleeve].strategy_name}</td>}
                        <td>{p.symbol}</td>
                        <td>{side(p.side)}</td>
                        <td className="n">{p.lots.toLocaleString('en-US')}</td>
                        <td className="n">{tradeTime(p.entry_ts, frame(p.sleeve))}</td>
                        <td className="n">{price(p.entry_price)}</td>
                        <td className="n">{price(p.price)}</td>
                        <td className="n">{price(p.stop)}</td>
                        <td className="n">{price(p.target)}</td>
                        <td className={`n ${tone(p.open_result)}`}>{money(p.open_result)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            <h3>Waiting orders</h3>
            {v.orders.length === 0 ? (
              <p>No order is waiting. Strategies add one when their setup appears.</p>
            ) : (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      {many && <th>Strategy</th>}
                      <th>Market</th>
                      <th>Order</th>
                      <th className="n">Lots</th>
                      <th className="n">At</th>
                      <th className="n">Stop</th>
                      <th className="n">Target</th>
                    </tr>
                  </thead>
                  <tbody>
                    {v.orders.map((o, i) => (
                      <tr key={i}>
                        {many && <td>{v.sleeves[o.sleeve].strategy_name}</td>}
                        <td>{o.symbol}</td>
                        <td>
                          {o.side > 0 ? 'Buy' : 'Sell'} {o.kind}
                        </td>
                        <td className="n">{o.lots.toLocaleString('en-US')}</td>
                        <td className="n">{o.level == null ? 'next bar' : price(o.level)}</td>
                        <td className="n">{price(o.stop)}</td>
                        <td className="n">{price(o.target)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}

        {v.curve.equity.some((e) => e !== v.capital) && (
          <>
            <h3>Result since the start</h3>
            <EquityChart
              height={260}
              curves={[
                { name: 'Result, open trades included', days: v.curve.ts.map(newYorkDays), values: v.curve.equity.map((e) => e - v.capital), color: '#1f5f4a' },
              ]}
            />
            <p className="hint">Deepest fall from a high: {pct(v.max_drawdown_pct)}.</p>
          </>
        )}

        <h3>Closed trades</h3>
        <Trades v={v} />

        <h3>Compared with the backtest</h3>
        <Backtest sleeves={v.sleeves} />

        {v.prop && <Prop prop={v.prop} start={s.start_day} />}

        <h3>How to read this</h3>
        <ul>
          <li>
            Prices are checked every five seconds. Trades follow the engine’s rules: a signal counts when its bar is complete,
            and the order is active from the next bar.
          </li>
          <li>
            If the app or MetaTrader 5 is closed, or the computer sleeps, the session catches up afterwards. Trades from that
            time are marked “added later”.
          </li>
          <li>
            The day’s last bar is taken from the market’s usual hours. On days with an early close, a strategy that should be
            flat by then keeps its trade until the next session.
          </li>
          {s.setup.warnings
            .filter(([level]) => level === 'info')
            .map(([, text]) => (
              <li key={text}>{text}</li>
            ))}
        </ul>
      </section>
    </>
  )
}

function Prices({ v }: { v: PaperView }) {
  return (
    <p className="hint" aria-live="off">
      {Object.entries(v.quotes)
        .map(([market, q]) => `${market} ${price(q.bid)}${q.fresh ? '' : ` (closed, last price ${clock(q.ts)})`}`)
        .join(' · ')}
      {Object.keys(v.quotes).length > 0 && ' · '}
      updated {clock(v.now)} New York
    </p>
  )
}

function Trades({ v }: { v: PaperView }) {
  const [shown, setShown] = useState(PAGE)
  const rows = v.trades.filter((t) => t.closed).reverse()
  if (rows.length === 0) return <p>No trade has closed yet.</p>
  const many = v.sleeves.length > 1
  return (
    <>
      <div className="table-scroll">
        <table className="trades">
          <thead>
            <tr>
              <th>#</th>
              {many && <th>Strategy</th>}
              <th>Market</th>
              <th>Side</th>
              <th className="n">Entered</th>
              <th className="n">Entry price</th>
              <th className="n">Exited</th>
              <th className="n">Exit price</th>
              <th>Exit</th>
              <th className="n">Net profit</th>
              <th className="n">R</th>
              <th className="n">At real quotes</th>
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, shown).map((t) => (
              <tr key={t.id}>
                <td>{t.id}</td>
                {many && <td>{v.sleeves[t.sleeve].strategy_name}</td>}
                <td>
                  {t.symbol}
                  {(t.late || (t.setup && t.setup !== 'entry')) && (
                    <small className="sub">
                      {[t.setup && t.setup !== 'entry' ? setupName(t.setup) : '', t.late ? 'added later' : ''].filter(Boolean).join(' · ')}
                    </small>
                  )}
                </td>
                <td>{side(t.side)}</td>
                <td className="n">{tradeTime(t.entry_ts, v.sleeves[t.sleeve].timeframe)}</td>
                <td className="n">{price(t.entry_price)}</td>
                <td className="n">{tradeTime(t.exit_ts, v.sleeves[t.sleeve].timeframe)}</td>
                <td className="n">{price(t.exit_price)}</td>
                <td>{t.exit_reason === 'end_of_test' ? 'Session stopped' : exitName(t.exit_reason)}</td>
                <td className={`n ${tone(t.net)}`}>{money(t.net)}</td>
                <td className={`n ${tone(t.r)}`}>{rMultiple(t.r)}</td>
                <td className="n">{t.slip == null ? '–' : money(t.net - t.slip)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {shown < rows.length && (
        <button type="button" onClick={() => setShown(shown + PAGE)}>
          Show {PAGE} more
        </button>
      )}
      <p className="hint">
        “At real quotes” repeats each trade with the first broker quote that reached its price, without the slippage estimate
        and without any delay of an order.
        {v.ticks.average != null &&
          ` On average that is ${money(Math.abs(v.ticks.average))} ${v.ticks.average > 0 ? 'worse' : 'better'} a trade than the engine’s estimate.`}
      </p>
    </>
  )
}

const VERDICT = {
  inside: 'Within the range luck allows',
  below: 'Worse than luck explains',
  above: 'Better than luck explains',
}

function Backtest({ sleeves }: { sleeves: PaperSleeve[] }) {
  return (
    <>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Strategy</th>
              <th className="n">Closed trades</th>
              <th className="n">Result, open trades included</th>
              <th className="n">Win rate</th>
              <th className="n">In the backtest</th>
              <th className="n">Average trade</th>
              <th className="n">In the backtest</th>
              <th>Verdict</th>
            </tr>
          </thead>
          <tbody>
            {sleeves.map((x) => {
              const b = x.backtest
              return (
                <tr key={x.run_id}>
                  <td>
                    <a href={`#/runs/${x.run_id}`}>{x.name}</a>
                    <small className="sub">
                      {x.markets.join(', ')} · {x.timeframe === '1d' ? 'daily' : x.timeframe} bars · about {num(b.per_week, 1)} trades a
                      week expected
                      {x.refused > 0 && ` · orders refused: ${int(x.refused)}`}
                      {x.too_small > 0 && ` · below the minimum lot: ${int(x.too_small)}`}
                    </small>
                  </td>
                  <td className="n">{int(x.trades)}</td>
                  <td className={`n ${tone(x.net_profit)}`}>{money(x.net_profit)}</td>
                  <td className="n">{pct(x.win_rate_pct, 0)}</td>
                  <td className="n">{pct(b.win_rate_pct, 0)}</td>
                  <td className={`n ${tone(b.own)}`}>{average(b.own, b.unit)}</td>
                  <td className="n">{average(b.average, b.unit)}</td>
                  <td>
                    {b.verdict ? VERDICT[b.verdict] : 'Needs 5 trades'}
                    {b.verdict && (
                      <small className="sub">
                        {average(b.low, b.unit)} to {average(b.high, b.unit)}
                      </small>
                    )}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <p className="hint">
        The range holds 90% of the averages that the same number of trades, drawn at random from the backtest, would give. Few
        trades give a wide range, so a result inside it does not prove that the strategy works.
      </p>
    </>
  )
}

function Prop({ prop, start }: { prop: NonNullable<PaperView['prop']>; start: string }) {
  const { check: c, rules } = prop
  return (
    <>
      <h3>{prop.firm ? `${prop.firm.firm}: ${prop.firm.program}` : 'Challenge'}</h3>
      <div className="stat-grid four">
        <Stat
          label={c.day ? `Started ${start}, decided ${c.day}` : `Started ${start}`}
          value={{ passed: 'Passed', failed: 'Failed', open: 'Undecided' }[c.result]}
          tone={c.result === 'passed' ? 'gain' : c.result === 'failed' ? 'loss' : ''}
        />
        <Stat label="Trading days" value={int(c.days)} />
        <Stat label={`Worst day, limit ${pct(rules.daily_loss_pct)}`} value={pct(c.worst_daily_loss_pct)} />
        <Stat
          label={rules.floating_loss_pct == null ? 'Deepest open loss, no limit' : `Deepest open loss, limit ${pct(rules.floating_loss_pct)}`}
          value={pct(c.worst_open_loss_pct)}
        />
      </div>
      {c.reason && <Notice level="high">It broke the {c.reason}. The session keeps trading so you can see what follows.</Notice>}
    </>
  )
}
