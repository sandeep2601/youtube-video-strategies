export type ParamValue = string | number | boolean

export type Param = {
  key: string
  label: string
  type: 'int' | 'float' | 'choice' | 'bool' | 'time'
  default: ParamValue
  help: string
  min: number | null
  max: number | null
  step: number | null
  choices: [string, string][]
  source: 'video' | 'assumption'
  show_when: [string, string] | null
  grid: ParamValue[]
}

export type StrategyMeta = {
  slug: string
  video_id: string
  name: string
  summary: string
  params: Param[]
  markets: string[]
  timeframes: string[]
  default_timeframe: string
  default_source: string
  default_years: number
  range_note: string
  assumptions: string[]
  benchmark: {
    label: string
    note: string
    metrics: Record<string, number>
    day_trading?: Record<string, number>
    trades_by_market?: Record<string, number>
  } | null
}

export const COST_FIELDS = [
  ['spread', 'Spread'],
  ['slippage', 'Slippage'],
  ['commission_per_lot_side', 'Commission / lot / side'],
  ['swap_long_pct', 'Swap long, % a year'],
  ['swap_short_pct', 'Swap short, % a year'],
  ['contract_size', 'Contract size'],
  ['min_lot', 'Minimum lot'],
  ['lot_step', 'Lot step'],
  ['leverage', 'Leverage'],
] as const
export type CostField = (typeof COST_FIELDS)[number][0]
export type InstrumentCosts = Record<CostField, number> & { estimated?: string[] }

export type Broker = {
  id: string
  name: string
  account_type: string
  note: string
  checked: string
  sources: { label: string; url: string }[]
  instruments: Record<string, InstrumentCosts>
}

export type PropRules = {
  profit_target_pct: number | null
  daily_loss_pct: number | null
  daily_loss_basis: 'start_balance' | 'max_balance_equity' | 'initial' | null
  daily_loss_action: 'fail' | 'pause'
  max_loss_pct: number | null
  floating_loss_pct?: number | null
  drawdown_type: 'static' | 'trailing_eod' | 'trailing_intraday'
  trail_locks_at_start: boolean
  consistency_pct: number | null
  min_days: number | null
  max_days: number | null
  overnight_allowed: boolean
  weekend_allowed: boolean
  flat_by: string | null
}

export type PropFirm = {
  id: string
  firm: string
  program: string
  market: string
  reference_size: number
  checked: string
  rules: PropRules
  note: string
  unverified: string[]
  sources: { label: string; url: string }[]
}

export type AccountTerms = {
  size: number
  fee: number
  targets_pct: number[]
  daily_loss_pct: number
  max_loss_pct: number
  min_days: number
  split_pct: number
  first_payout_days: number
  payout_days: number
  payout_cap_pct: number | null
  good_days: number
  good_day_pct: number
  fee_refund: boolean
}

export type AccountFirm = {
  id: string
  firm: string
  program: string
  checked: string
  terms: AccountTerms
  max_funded: number
  risk_limit_eval_pct: number | null
  risk_limit_funded_pct: number | null
  bullet_rule: string
  door_rule: string
  note: string
  unverified: string[]
  sources: { label: string; url: string }[]
}

export type AccountPlan = {
  accounts: number
  pipeline: number
  stagger: boolean
  on_weeks: number
  off_weeks: number
  payout_pct: number
  rest_weeks: number
  drop_pct: number | null
  funded_risk_pct: number
  budget: number
  weeks: number
}

export type AccountsConfig = {
  run_id: string | null
  model: { win_rate_pct: number; reward: number; trades_per_week: number; cost_r: number }
  terms: AccountTerms
  bullet: { kind: 'bullet'; risk_pct: number; full_win_r: number | null; wins_to_pass: number }
  plan: AccountPlan
  paths: number
}

export type EvaluationResult = {
  key: 'bullet' | 'large' | 'small'
  phase1_pct: number
  pass_pct: number
  fail_pct: number
  open_pct: number
  fail_daily_pct: number
  margin_pct: number
  median_days: number | null
  average_trades: number
  fee_per_funded: number | null
}

export type AccountResult = {
  key: 'door' | 'together' | 'keep' | 'steady' | 'single'
  net: Percentiles & { mean: number }
  margin: number
  loss_pct: number
  broke_pct: number
  no_payout_pct: number
  fees: number
  paid: number
  refunds: number
  bought: number
  funded: number
  payouts: number
  lost: number
  dropped: number
  out_of_pocket: { p50: number; p95: number }
  refusal_pct: number | null
  fan: MonteCarlo['fan']
}

export type AccountsResult = {
  config: AccountsConfig & { bullet: { full_win_r: number } }
  trader: {
    name: string | null
    expectancy_r: number
    win_rate_pct: number
    average_win_r: number | null
    trades_per_week: number
    trades: number | null
    weeks: number | null
  }
  evaluations: EvaluationResult[]
  no_edge_pct: number
  ladder: {
    trade: number
    balance: number
    risk: number
    risk_pct: number
    limited: boolean
    after_win: number
    after_loss: number
    fails: boolean
  }[][]
  accounts: AccountResult[]
}

export type Meta = {
  strategies: StrategyMeta[]
  markets: { symbol: string; name: string; asset_class: string }[]
  sources: { id: string; name: string }[]
  yahoo_days: Record<string, number | null>
  brokers: Broker[]
  prop_firms: PropFirm[]
  prop_accounts: AccountFirm[]
  objectives: { id: string; name: string }[]
}

export type RunConfig = {
  name: string
  strategy: string
  params: Record<string, ParamValue>
  source: string
  timeframe: string
  markets: string[]
  start: string
  end: string
  capital: number
  broker: string
  costs: Record<string, Partial<Record<CostField, number>>>
  cost_scaling: 'price' | 'fixed'
  use_data_spread: boolean
  prop_firm: string | null
  prop_rules: PropRules | null
}

export type RunCard = {
  id: string
  created: string
  name: string
  strategy: string
  config: RunConfig
  broker_name: string
  card: Record<string, number | null> & { prop?: string }
}

export type Trade = {
  id: number
  symbol: string
  side: number
  lots: number
  entry_ts: number
  entry_price: number
  stop: number | null
  exit_ts: number
  exit_price: number
  exit_reason: string
  gross: number
  spread_cost: number
  slippage_cost: number
  commission: number
  swap: number
  net: number
  r: number | null
  ambiguous: boolean
  gap: boolean
  setup?: string
}

type Group = {
  trades: number
  win_rate_pct: number | null
  net_profit: number
  profit_factor: number | null
  expectancy_r: number | null
  swap: number
  avg_days_held: number | null
}

export type Summary = Record<string, number | null> & {
  yearly: { year: number; return_pct: number; max_drawdown_pct: number }[]
  monthly: { year: number; month: number; return_pct: number }[]
  by_market: (Group & { market: string })[]
  by_exit: (Group & { reason: string })[]
  by_setup?: (Group & { setup: string })[]
}

export type Percentiles = Record<'p5' | 'p25' | 'p50' | 'p75' | 'p95', number>
export type Histogram = { edges: number[]; counts: number[] }

export type MonteCarlo = {
  method: string
  runs: number
  sample_size: number
  final_equity: Percentiles
  max_drawdown_pct: Percentiles
  prob_loss_pct: number
  dd_limit_pct: number
  prob_dd_over_limit_pct: number
  prob_halved_pct: number
  fan: { x: number[]; unit: string } & Record<keyof Percentiles, number[]>
  final_hist: Histogram
  dd_hist: Histogram
  actual: { final_equity: number; max_drawdown_pct: number }
  prop?: { pass_pct: number; fail_pct: number; open_pct: number }
}

export type FoldMetrics = {
  return_pct: number
  cagr_pct: number | null
  max_drawdown_pct: number
  profit_factor: number | null
  sharpe: number | null
  trades: number
}

type Joined = FoldMetrics & { win_rate_pct: number | null; profitable_folds: number }

export type WalkForward = {
  in_months: number
  out_months: number
  anchored: boolean
  objective_label: string
  combinations: number
  backtests: number
  tuned: string[]
  base_params: Record<string, ParamValue>
  folds: {
    fold: number
    in_start: string
    in_end: string
    out_start: string
    out_end: string
    chosen: Record<string, ParamValue>
    fallback: boolean
    in: FoldMetrics
    out: FoldMetrics
    base_out: FoldMetrics
  }[]
  tuned_curve: { day: number[]; equity: number[] }
  base_curve: { day: number[]; equity: number[] }
  summary: {
    tuned: Joined
    fixed: Joined
    folds: number
    distinct_choices: number
    in_annual_pct: number
    out_annual_pct: number
    efficiency_pct: number | null
  }
}

export type OptimizeRow = {
  params: Record<string, number>
  near?: number | null
  return_pct: number
  cagr_pct: number | null
  max_drawdown_pct: number
  profit_factor: number | null
  sharpe: number | null
  calmar: number | null
  trades: number
  win_rate_pct: number | null
}

export type OptimizeResult = {
  objective: 'sharpe' | 'calmar' | 'cagr_pct' | 'profit_factor'
  objective_label: string
  axes: Record<string, number[]>
  rows: OptimizeRow[]
  best: Record<string, number> | null
  min_trades: number
  unranked: number
  original: OptimizeRow
  search_start: string
  search_end: string
  search_years: number
  hidden_start: string
  hidden_end: string
  hidden_months: number
  combinations: number
  luck_sharpe: number | null
}

export type Reveal = {
  params: Record<string, number>
  hidden_start: string
  hidden_end: string
  opened: string
  tried_before: number
  chosen: OptimizeRow & { curve: { day: number[]; equity: number[] } }
  original: OptimizeRow & { curve: { day: number[]; equity: number[] } }
}

export type Optimization = { result: OptimizeResult | null; tried: number; reveals: Reveal[] }

export type PropReport = {
  firm: PropFirm | null
  rules: PropRules
  check: {
    result: 'passed' | 'failed' | 'open'
    reason?: string
    day: string | null
    days: number
    worst_daily_loss_pct: number
    worst_open_loss_pct?: number
    closest_to_limit_pct: number | null
    paused_days: number
    overnight_days: number
  }
  rolling: {
    starts: number
    passed: number
    failed: number
    open: number
    pass_pct: number | null
    median_days_to_pass: number | null
    rows: { start: string; result: string; reason: string | null; days: number }[]
  } | null
}

export type PortfolioLimits = Record<
  'max_open_risk_pct' | 'max_class_risk_pct' | 'max_open_trades' | 'max_per_market' | 'daily_stop_pct',
  number | null
>

export type PortfolioConfig = {
  name: string
  sleeves: { run_id: string; share_pct: number }[]
  capital: number
  start: string
  end: string
  broker: string | null
  limits: PortfolioLimits
  prop_firm: string | null
}

export type PortfolioCard = {
  id: string
  created: string
  name: string
  start: string
  end: string
  sleeves: string[]
  card: Record<string, number | null>
  prop: 'passed' | 'failed' | 'open' | null
}

export type Brief = {
  net_profit: number
  return_pct: number
  max_drawdown_pct: number
  sharpe: number | null
  profit_factor: number | null
  trades: number
  expectancy_r: number | null
}

export type PortfolioSleeve = Omit<Brief, 'return_pct' | 'sharpe'> & {
  run_id: string
  name: string
  strategy: string
  strategy_name: string
  timeframe: string
  source: string
  broker_name: string
  markets: string[]
  share_pct: number
  win_rate_pct: number | null
  refused: number
  cut: number
  margin_refused: number
  too_small: number
  alone: Brief
  result: number[]
}

export type PortfolioReport = {
  id: string
  created: string
  name: string
  config: PortfolioConfig
  summary: Summary
  stats: Record<string, number>
  equity: { day: number[]; equity: number[]; low: number[]; balance: number[] }
  peaks: { risk_pct: number[]; margin_pct: number[]; open: number[] }
  sleeves: PortfolioSleeve[]
  separate: { equity: number[]; net_profit: number; max_drawdown_pct: number }
  no_limits: (Brief & { equity: number[] }) | null
  correlation: { weeks: number; matrix: (number | null)[][]; average: number | null; noise: number } | null
  fall: { from: string; to: string; pct: number; amount: number; by: number[] } | null
  trades: (Pick<
    Trade,
    'id' | 'symbol' | 'side' | 'lots' | 'entry_ts' | 'entry_price' | 'exit_ts' | 'exit_price' | 'exit_reason' | 'net' | 'r'
  > & { sleeve: number })[]
  warnings: Report['warnings']
  prop: PropReport | null
  monte_carlo: MonteCarlo | null
}

export type PaperConfig = {
  name: string
  run_id: string | null
  portfolio_id: string | null
  capital: number
  broker: string | null
  prop_firm: string | null
}

export type PaperCard = {
  id: string
  created: string
  name: string
  status: 'running' | 'stopping' | 'stopped' | 'ended'
  opened: number
  message: string | null
  capital: number
  strategies: string[]
  equity: number | null
  open: number
  trades: number
  prop: 'passed' | 'failed' | 'open' | null
}

export type PaperSleeve = {
  run_id: string
  name: string
  strategy: string
  strategy_name: string
  timeframe: string
  markets: string[]
  share_pct: number
  trades: number
  win_rate_pct: number | null
  net_profit: number
  refused: number
  too_small: number
  backtest: {
    trades: number
    per_week: number
    unit: 'R' | '%'
    win_rate_pct: number | null
    average: number | null
    own: number | null
    low: number | null
    high: number | null
    verdict: 'inside' | 'below' | 'above' | null
  }
}

export type PaperView = {
  now: number
  capital: number
  equity: number
  balance: number
  day_start: number
  margin: number
  max_drawdown_pct: number
  positions: {
    trade: number
    sleeve: number
    symbol: string
    side: number
    lots: number
    entry_ts: number
    entry_price: number
    stop: number | null
    target: number | null
    price: number
    open_result: number
    risk: number
  }[]
  orders: {
    sleeve: number
    symbol: string
    side: number
    kind: string
    lots: number
    level: number | null
    stop: number | null
    target: number | null
    setup: string
  }[]
  /** `slip` is how much worse the real quotes were than the engine's prices, in dollars. */
  trades: (PortfolioReport['trades'][number] & { closed: boolean; late: boolean; slip: number | null; setup: string })[]
  sleeves: PaperSleeve[]
  quotes: Record<string, { bid: number; ask: number; ts: number; fresh: boolean }>
  curve: { ts: number[]; equity: number[] }
  ticks: { trades: number; average: number | null }
  prop: Pick<PropReport, 'firm' | 'rules' | 'check'> | null
  ended?: string
}

export type PaperSession = PaperCard & {
  start_day: string
  setup: { limits: PortfolioLimits; broker_name: string; prop_firm: string | null; warnings: ['high' | 'medium' | 'info', string][] }
  view: Partial<PaperView> | null
}

export type DataQuality = {
  symbol: string
  timeframe: string
  bars: number
  first_day: string
  last_day: string
  missing_days: number
  missing_pct: number
  jumps: number
  ticker?: string
  fetched_at?: string
  note: string
}

export type Report = {
  id: string
  created: string
  name: string
  config: RunConfig
  summary: Summary
  warnings: { level: 'high' | 'medium' | 'info'; text: string }[]
  equity: { day: number[]; equity: number[]; low: number[]; balance: number[] }
  benchmark: number[]
  trades: Trade[]
  instruments: Record<string, InstrumentCosts>
  data: DataQuality[]
  source_name: string
  broker_name: string
  strategy: StrategyMeta
  prop?: PropReport
  monte_carlo: MonteCarlo | null
  walk_forward: WalkForward | null
}

export type ChartData = {
  market: string
  name: string
  timeframe: string
  bars: [number, number, number, number, number][]
  lines: { name: string; color: string; values: (number | null)[] }[]
  trades: {
    id: number
    side: number
    entry_time: number
    exit_time: number
    entry_price: number
    exit_price: number
    net: number
    r: number | null
    exit_reason: string
  }[]
}

export type Job = {
  id: string
  status: 'queued' | 'running' | 'done' | 'failed' | 'cancelled'
  progress: number
  message: string
  result: string | null
  error: string | null
}

export type Mt5Status = {
  company: string
  server: string
  currency: string
  symbols: Record<string, { broker_symbol: string } | null>
}

export class EngineOffline extends Error {
  constructor() {
    super('The backtest engine is not running.')
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api${path}`, init)
  } catch {
    throw new EngineOffline()
  }
  const json = response.headers.get('content-type')?.includes('json')
  // the dev server answers for the engine with a plain-text error when the engine is down
  if (!json) throw new EngineOffline()
  const body = await response.json()
  if (!response.ok) {
    throw new Error(typeof body.detail === 'string' ? body.detail : 'The engine rejected the request.')
  }
  return body as T
}

const send = (method: string, body?: unknown): RequestInit => ({
  method,
  headers: { 'content-type': 'application/json' },
  body: body === undefined ? undefined : JSON.stringify(body),
})

export const api = {
  meta: () => request<Meta>('/meta'),
  mt5: () => request<Mt5Status>('/mt5'),
  runs: () => request<RunCard[]>('/runs'),
  run: (id: string) => request<Report>(`/runs/${id}`),
  rename: (id: string, name: string) => request(`/runs/${id}`, send('PATCH', { name })),
  remove: (id: string) => request(`/runs/${id}`, send('DELETE')),
  chart: (id: string, market: string) => request<ChartData>(`/runs/${id}/chart?market=${market}`),
  tradeChart: (id: string, trade: number) => request<ChartData>(`/runs/${id}/trades/${trade}/chart`),
  backtest: (config: RunConfig) => request<{ job: string }>('/backtests', send('POST', config)),
  monteCarlo: (id: string, body: unknown) =>
    request<MonteCarlo>(`/runs/${id}/montecarlo`, send('POST', body)),
  walkForward: (id: string, body: unknown) =>
    request<{ job: string }>(`/runs/${id}/walkforward`, send('POST', body)),
  optimization: (id: string) => request<Optimization>(`/runs/${id}/optimize`),
  optimize: (id: string, body: unknown) => request<{ job: string }>(`/runs/${id}/optimize`, send('POST', body)),
  reveal: (id: string, params: Record<string, number>) =>
    request<{ job: string }>(`/runs/${id}/optimize/reveal`, send('POST', { params })),
  portfolios: () => request<PortfolioCard[]>('/portfolios'),
  portfolio: (id: string) => request<PortfolioReport>(`/portfolios/${id}`),
  combine: (config: PortfolioConfig) => request<{ job: string }>('/portfolios', send('POST', config)),
  renamePortfolio: (id: string, name: string) => request(`/portfolios/${id}`, send('PATCH', { name })),
  removePortfolio: (id: string) => request(`/portfolios/${id}`, send('DELETE')),
  paperSessions: () => request<PaperCard[]>('/paper'),
  paperSession: (id: string) => request<PaperSession>(`/paper/${id}`),
  startPaper: (config: PaperConfig) => request<{ job: string }>('/paper', send('POST', config)),
  stopPaper: (id: string) => request(`/paper/${id}/stop`, send('POST')),
  renamePaper: (id: string, name: string) => request(`/paper/${id}`, send('PATCH', { name })),
  removePaper: (id: string) => request(`/paper/${id}`, send('DELETE')),
  /** The finished job carries the AccountsResult as JSON text. */
  accounts: (config: AccountsConfig) => request<{ job: string }>('/accounts', send('POST', config)),
  job: (id: string) => request<Job>(`/jobs/${id}`),
  cancel: (id: string) => request<Job>(`/jobs/${id}/cancel`, send('POST')),
  exportUrl: (id: string, format: 'html' | 'xlsx' | 'csv') => `/api/runs/${id}/export?format=${format}`,
}
