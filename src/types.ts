export type FactStatus =
  | 'confirmed'
  | 'self-reported'
  | 'overstated'
  | 'conflict'
  | 'partial'

export type VideoReport = {
  id: string
  title: string
  url: string
  channel: string
  published: string
  duration: string
  views: string
  likes: string
  comments: string
  status: 'ready' | 'pending'
  summary: string
  verdict: string
  stats: { label: string; value: string }[]
  chapters: { time: string; title: string; detail: string }[]
  overview: string[]
  strategyDefinition: string
  strategySteps: {
    title: string
    body: string
    rows?: { label: string; value: string }[]
  }[]
  tradeExample: { stage: string; action: string; example: string }[]
  factChecks: {
    claim: string
    check: string
    status: FactStatus
  }[]
  marketTable: { item: string; video: string; record: string }[]
  risks: string[]
  gaps: { gap: string; why: string }[]
  notes: string[]
}

export type PendingVideo = {
  id: string
  title: string
  channel?: string
  url?: string
  status: 'pending'
}
