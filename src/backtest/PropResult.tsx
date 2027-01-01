import type { PropReport } from './api'
import { int, pct } from './format'
import { Notice, Stat } from './ui'

/** The outcome of a prop-firm challenge, for a single strategy or a portfolio. */
export default function PropResult({
  prop,
  start,
  empty,
  flatHint = false,
}: {
  prop: PropReport | null
  start: string
  empty: string
  flatHint?: boolean
}) {
  if (!prop) {
    return (
      <section className="section">
        <p>{empty}</p>
      </section>
    )
  }
  const { check: c, rolling: r } = prop
  const verdict = { passed: 'Passed', failed: 'Failed', open: 'Undecided' }[c.result]
  return (
    <section className="section">
      <h3>{prop.firm ? `${prop.firm.firm}: ${prop.firm.program}` : 'My own rules'}</h3>
      <div className="stat-grid four">
        <Stat label={c.day ? `Started ${start}, decided ${c.day}` : 'Started on the first day'} value={verdict} tone={c.result === 'passed' ? 'gain' : c.result === 'failed' ? 'loss' : ''} />
        <Stat label="Passed, starting every month" value={pct(r?.pass_pct, 0)} />
        <Stat label="Typical trading days to pass" value={int(r?.median_days_to_pass)} />
        <Stat label="Worst single day in that attempt" value={pct(c.worst_daily_loss_pct)} />
      </div>
      {c.reason && <Notice level="high">The first attempt broke the {c.reason} after {c.days} trading days.</Notice>}
      {c.overnight_days > 0 && (
        <Notice level="high">
          These rules forbid overnight positions, and the strategy held one on {c.overnight_days} days. The firm would
          have closed them.
          {flatHint &&
            ' Use the “Flat at the daily close” version for this challenge.'}
        </Notice>
      )}
      {c.paused_days > 0 && (
        <Notice level="medium">
          The daily limit was reached on {c.paused_days} days. The firm would have paused trading then; the backtest kept going.
        </Notice>
      )}
      {prop.rules.floating_loss_pct != null && c.worst_open_loss_pct != null && (
        <p>
          All open positions together may lose at most {pct(prop.rules.floating_loss_pct)} of the account. The deepest open
          loss in the first attempt was {pct(c.worst_open_loss_pct)}.
        </p>
      )}
      {r ? (
        <>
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
        </>
      ) : (
        <p>
          The monthly restarts are left out: these strategies measure their risk in different ways, so their trades cannot
          be resized to a fresh account with one number.
        </p>
      )}
      {prop.firm && (
        <>
          <h3>Rules this check leaves out</h3>
          <p>{prop.firm.note}</p>
        </>
      )}
    </section>
  )
}
