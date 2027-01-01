import type { ReactNode } from 'react'
import type { Job } from './api'

export function Notice({ level, children }: { level: 'high' | 'medium' | 'info'; children: ReactNode }) {
  return (
    <p className={`notice ${level}`} role={level === 'high' ? 'alert' : undefined}>
      {children}
    </p>
  )
}

export function OfflineNotice({ onRetry }: { onRetry: () => void }) {
  return (
    <section className="empty-state">
      <h2>The backtest engine is not running</h2>
      <p>
        Close the dashboard’s terminal window, then run <code>npm start</code> in the project folder. It starts the
        engine and the dashboard together. The first time, run <code>npm run engine:setup</code> before that.
      </p>
      <button className="primary" type="button" onClick={onRetry}>
        Try again
      </button>
    </section>
  )
}

export function JobProgress({ job, onCancel }: { job: Job; onCancel?: () => void }) {
  const percent = Math.round(job.progress * 100)
  return (
    <div className="job">
      <div
        className="job-track"
        role="progressbar"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={percent}
        aria-label={job.message}
      >
        <i style={{ width: `${percent}%` }} />
      </div>
      <span>{job.message}</span>
      {onCancel && (
        <button type="button" onClick={onCancel}>
          Cancel
        </button>
      )}
    </div>
  )
}

export function Sources({ items }: { items: { label: string; url: string }[] }) {
  if (!items.length) return null
  return (
    <ul className="sources">
      {items.map((s) => (
        <li key={s.url}>
          <a href={s.url} target="_blank" rel="noreferrer">
            {s.label}
          </a>
        </li>
      ))}
    </ul>
  )
}

export function Stat({ label, value, tone = '' }: { label: string; value: string; tone?: string }) {
  return (
    <div className="stat">
      <strong className={tone}>{value}</strong>
      <span>{label}</span>
    </div>
  )
}
