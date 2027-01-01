const DASH = '–'
export const COLORS = ['#1f5f4a', '#b08d57', '#3b5b8c', '#a4452c']

type Num = number | null | undefined

export const money = (v: Num, digits = 0) =>
  v == null
    ? DASH
    : `${Number(v.toFixed(digits)) < 0 ? '−' : ''}$${Math.abs(v).toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })}`
export const pct = (v: Num, digits = 1) =>
  v == null ? DASH : `${v < 0 ? '−' : ''}${Math.abs(v).toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })}%`
export const num = (v: Num, digits = 2) => (v == null ? DASH : v.toFixed(digits).replace('-', '−'))
export const int = (v: Num) => (v == null ? DASH : Math.round(v).toLocaleString('en-US'))
export const rMultiple = (v: Num) => (v == null ? DASH : `${v >= 0 ? '+' : '−'}${Math.abs(v).toFixed(2)}R`)
export const price = (v: Num) =>
  v == null ? DASH : v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: Math.abs(v) < 100 ? 3 : 2 })
export const words = (v: string) => v.replaceAll('_', ' ')

export const dayIso = (day: number) => new Date(day * 86_400_000).toISOString().slice(0, 10)

const NEW_YORK = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'America/New_York',
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
})

/** Trade times arrive as UTC nanoseconds. Daily bars carry a date only. */
export function tradeTime(ns: number, timeframe: string) {
  const date = new Date(ns / 1_000_000)
  return timeframe === '1d' ? date.toISOString().slice(0, 10) : NEW_YORK.format(date).replace(',', '')
}

/** New York clock time as days since 1970, for charts that print their axis in UTC. */
export function newYorkDays(ns: number) {
  const ms = ns / 1_000_000
  return (Date.parse(`${NEW_YORK.format(new Date(ms)).replace(', ', 'T')}Z`) + (ms % 60_000)) / 86_400_000
}

export const tone = (v: Num) => (v == null || v === 0 ? '' : v > 0 ? 'gain' : 'loss')

const EXIT_NAMES: Record<string, string> = {
  atr_stop: 'Fixed ATR stop',
  daily_loss_stop: 'Daily loss stop',
  trailing_stop: 'Trailing stop',
  end_of_test: 'Test ended',
  below_stop_at_reopen: 'Below stop at reopen',
  margin_stop_out: 'Margin stop-out',
  signal_flip: 'Signal reversed',
  signal_flat: 'Signal ended',
  resized: 'Resized',
  session_end: 'Session ended',
  time_exit: 'Time limit',
  stop: 'Stop',
  target: 'Target',
  breakeven: 'Breakeven stop',
  line_break: 'Closed through the line',
  trail: 'Trailing stop',
}
export const setupName = (setup: string) => words(setup).replace(/^./, (c) => c.toUpperCase())
export const exitName = (reason: string) => EXIT_NAMES[reason] ?? words(reason)
