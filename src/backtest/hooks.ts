import { useCallback, useEffect, useRef, useState } from 'react'
import { EngineOffline, api, type Job } from './api'

export type Route =
  | { page: 'library' }
  | { page: 'backtest'; strategy?: string; from?: string; set?: string }
  | { page: 'optimize'; id?: string }
  | { page: 'portfolio'; id?: string; tab: string }
  | { page: 'paper'; id?: string }
  | { page: 'accounts'; method: 'bullet' | 'door' }
  | { page: 'runs' }
  | { page: 'run'; id: string; tab: string }

export function parseRoute(hash: string): Route {
  const [path, query = ''] = hash.replace(/^#\/?/, '').split('?')
  const parts = path.split('/').filter(Boolean)
  const params = new URLSearchParams(query)
  if (parts[0] === 'backtest') {
    return { page: 'backtest', strategy: parts[1], from: params.get('from') ?? undefined, set: params.get('set') ?? undefined }
  }
  if (parts[0] === 'optimize') return { page: 'optimize', id: parts[1] }
  if (parts[0] === 'portfolio') return { page: 'portfolio', id: parts[1], tab: parts[2] ?? 'overview' }
  if (parts[0] === 'paper') return { page: 'paper', id: parts[1] }
  if (parts[0] === 'accounts') return { page: 'accounts', method: parts[1] === 'door' ? 'door' : 'bullet' }
  if (parts[0] === 'runs' && parts[1]) return { page: 'run', id: parts[1], tab: parts[2] ?? 'overview' }
  if (parts[0] === 'runs') return { page: 'runs' }
  return { page: 'library' }
}

export function useRoute(): Route {
  const [route, setRoute] = useState(() => parseRoute(window.location.hash))
  useEffect(() => {
    const onChange = () => setRoute(parseRoute(window.location.hash))
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])
  return route
}

export type Loaded<T> = { data: T | null; error: Error | null; reload: () => void }

/** Loads once per key and ignores answers that arrive after the key changed. */
export function useLoad<T>(load: () => Promise<T>, key: string): Loaded<T> {
  const [state, setState] = useState<{ key: string; data: T | null; error: Error | null }>({
    key,
    data: null,
    error: null,
  })
  const [turn, setTurn] = useState(0)
  const loader = useRef(load)
  useEffect(() => {
    loader.current = load
  })
  useEffect(() => {
    let live = true
    loader.current().then(
      (data) => live && setState({ key, data, error: null }),
      (error: Error) => live && setState({ key, data: null, error }),
    )
    return () => {
      live = false
    }
  }, [key, turn])
  const reload = useCallback(() => setTurn((n) => n + 1), [])
  const current = state.key === key
  return { data: current ? state.data : null, error: current ? state.error : null, reload }
}

/** Loads like `useLoad` and again every few milliseconds while the page is visible. */
export function useLive<T>(load: () => Promise<T>, key: string, every: number): Loaded<T> {
  const loaded = useLoad(load, key)
  const { reload } = loaded
  useEffect(() => {
    const timer = window.setInterval(() => !document.hidden && reload(), every)
    return () => window.clearInterval(timer)
  }, [every, reload])
  return loaded
}

/** Starts a background job and follows it until it ends. */
export function useJob(onDone: (result: string) => void) {
  const [job, setJob] = useState<Job | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [id, setId] = useState<string | null>(null)
  const done = useRef(onDone)
  useEffect(() => {
    done.current = onDone
  })

  useEffect(() => {
    if (!id) return
    let live = true
    let timer = 0
    let missed = 0
    const poll = async () => {
      try {
        const next = await api.job(id)
        if (!live) return
        missed = 0
        setJob(next)
        if (next.status === 'queued' || next.status === 'running') {
          timer = window.setTimeout(poll, 350)
          return
        }
        setId(null)
        setJob(null)
        if (next.status === 'done' && next.result) done.current(next.result)
        if (next.status === 'failed') setError(next.error ?? 'The job failed.')
      } catch (problem) {
        if (!live) return
        // a busy engine can miss an answer; give up only when it stays silent
        if (problem instanceof EngineOffline && ++missed < 10) {
          timer = window.setTimeout(poll, 1500)
          return
        }
        setId(null)
        setJob(null)
        setError((problem as Error).message)
      }
    }
    void poll()
    return () => {
      live = false
      window.clearTimeout(timer)
    }
  }, [id])

  const start = useCallback(async (begin: () => Promise<{ job: string }>) => {
    setError(null)
    setJob({ id: '', status: 'queued', progress: 0, message: 'Starting', result: null, error: null })
    try {
      setId((await begin()).job)
    } catch (problem) {
      setJob(null)
      setError((problem as Error).message)
    }
  }, [])

  const cancel = useCallback(() => {
    if (id) void api.cancel(id).catch(() => undefined)
  }, [id])

  return { job, error, start, cancel }
}
