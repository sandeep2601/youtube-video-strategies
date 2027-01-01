import { Suspense, lazy, useEffect, useMemo, useState } from 'react'
import { api } from './backtest/api'
import { useLoad, useRoute } from './backtest/hooks'
import { analyzedVideos } from './data/videos'
import type { PendingVideo, VideoReport } from './types'
import './App.css'
import './backtest/backtest.css'

const BacktestPage = lazy(() => import('./backtest/BacktestPage'))
const RunsPage = lazy(() => import('./backtest/RunsPage'))
const OptimizePage = lazy(() => import('./backtest/OptimizePage'))
const PortfolioPage = lazy(() => import('./backtest/PortfolioPage'))
const PortfolioReportPage = lazy(() => import('./backtest/PortfolioReportPage'))
const PaperPage = lazy(() => import('./backtest/PaperPage'))
const PaperSessionPage = lazy(() => import('./backtest/PaperSessionPage'))
const RunPage = lazy(() => import('./backtest/RunPage'))
const AccountsPage = lazy(() => import('./backtest/AccountsPage'))

/** Videos that teach how to run prop-firm accounts; they have no entries to backtest. */
const ACCOUNT_METHODS: Record<string, string> = { '4R6yZ1BGakM': 'bullet', '8FXbZRS4Gq4': 'door' }

const STORAGE_KEY = 'youtube-video-strategies-pending'
const MENU_KEY = 'youtube-video-strategies-menu-collapsed'
const SECTIONS = [
  { id: 'overview', label: 'Overview' },
  { id: 'strategy', label: 'Strategy' },
  { id: 'trade', label: 'Trade example' },
  { id: 'factcheck', label: 'Fact-check' },
  { id: 'risks', label: 'Risks' },
] as const

type SectionId = (typeof SECTIONS)[number]['id']
type LibraryItem = VideoReport | PendingVideo

function loadMenuCollapsed(): boolean {
  try {
    return localStorage.getItem(MENU_KEY) === '1'
  } catch {
    return false
  }
}

function loadPending(): PendingVideo[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return []
    const parsed = JSON.parse(raw) as PendingVideo[]
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

function statusLabel(status: VideoReport['factChecks'][number]['status']) {
  switch (status) {
    case 'confirmed':
      return 'Confirmed'
    case 'self-reported':
      return 'Self-reported'
    case 'overstated':
      return 'Overstated'
    case 'conflict':
      return 'Conflict'
    case 'partial':
      return 'Partial'
  }
}

export default function App() {
  const route = useRoute()
  const link = (href: string, label: string, active: boolean) => (
    <a href={href} className={active ? 'active' : ''} aria-current={active ? 'page' : undefined}>
      {label}
    </a>
  )
  return (
    <div className="app">
      <nav className="app-nav" aria-label="Main">
        {link('#/', 'Strategies', route.page === 'library')}
        {link('#/backtest', 'Backtest', route.page === 'backtest')}
        {link('#/optimize', 'Optimize', route.page === 'optimize')}
        {link('#/portfolio', 'Portfolio', route.page === 'portfolio')}
        {link('#/paper', 'Paper trading', route.page === 'paper')}
        {link('#/accounts/bullet', 'Prop accounts', route.page === 'accounts')}
        {link('#/runs', 'Saved runs', route.page === 'runs' || route.page === 'run')}
      </nav>
      {/* stays mounted so the open report is still there after visiting another page */}
      <div className="library" hidden={route.page !== 'library'}>
        <Library />
      </div>
      {route.page !== 'library' && (
        <main className="page">
          <Suspense fallback={<p className="loading">Loading…</p>}>
            {route.page === 'backtest' && <BacktestPage strategy={route.strategy} from={route.from} set={route.set} />}
            {route.page === 'optimize' && <OptimizePage id={route.id} />}
            {route.page === 'portfolio' &&
              (route.id ? <PortfolioReportPage id={route.id} tab={route.tab} /> : <PortfolioPage />)}
            {route.page === 'paper' && (route.id ? <PaperSessionPage id={route.id} /> : <PaperPage />)}
            {route.page === 'accounts' && <AccountsPage method={route.method} />}
            {route.page === 'runs' && <RunsPage />}
            {route.page === 'run' && <RunPage id={route.id} tab={route.tab} />}
          </Suspense>
        </main>
      )}
    </div>
  )
}

function Library() {
  const [pending, setPending] = useState<PendingVideo[]>(() => loadPending())
  const [query, setQuery] = useState('')
  const [selectedId, setSelectedId] = useState(analyzedVideos[0]?.id ?? '')
  const [section, setSection] = useState<SectionId>('overview')
  const [draftTitle, setDraftTitle] = useState('')
  const [menuOpen, setMenuOpen] = useState(false)
  const [menuCollapsed, setMenuCollapsed] = useState(() => loadMenuCollapsed())
  const [narrow, setNarrow] = useState(
    () => window.matchMedia('(max-width: 900px)').matches,
  )

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(pending))
  }, [pending])

  useEffect(() => {
    localStorage.setItem(MENU_KEY, menuCollapsed ? '1' : '0')
  }, [menuCollapsed])

  useEffect(() => {
    const media = window.matchMedia('(max-width: 900px)')
    const onChange = () => setNarrow(media.matches)
    media.addEventListener('change', onChange)
    return () => media.removeEventListener('change', onChange)
  }, [])

  const library = useMemo<LibraryItem[]>(() => {
    const readyIds = new Set(analyzedVideos.map((video) => video.id))
    const extras = pending.filter((item) => !readyIds.has(item.id))
    return [...analyzedVideos, ...extras]
  }, [pending])

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase()
    if (!needle) return library
    return library.filter((item) => {
      const channel = 'channel' in item && item.channel ? item.channel : ''
      return (
        item.title.toLowerCase().includes(needle) ||
        channel.toLowerCase().includes(needle)
      )
    })
  }, [library, query])

  const selected = library.find((item) => item.id === selectedId) ?? library[0]

  function addTitle() {
    const title = draftTitle.trim()
    if (!title) return
    const id = `pending-${Date.now()}`
    setPending((current) => [...current, { id, title, status: 'pending' }])
    setSelectedId(id)
    setDraftTitle('')
    setMenuOpen(false)
  }

  function removePending(id: string) {
    setPending((current) => current.filter((item) => item.id !== id))
    if (selectedId === id) {
      setSelectedId(analyzedVideos[0]?.id ?? '')
    }
  }

  return (
    <div className={`shell ${menuCollapsed ? 'menu-collapsed' : ''}`}>
      <aside
        id="video-menu"
        className={`sidebar ${menuOpen ? 'open' : ''}`}
      >
        <div className="brand">
          <div className="brand-row">
            <p className="eyebrow">Youtube Video Strategies</p>
            <button
              className="menu-collapse"
              type="button"
              aria-expanded="true"
              aria-controls="video-menu"
              onClick={() => {
                if (narrow) {
                  setMenuOpen(false)
                  return
                }
                setMenuCollapsed(true)
              }}
            >
              Collapse menu
            </button>
          </div>
          <h1>Strategy library</h1>
          <p className="brand-copy">
            Select a title to open the strategy report.
          </p>
        </div>

        <label className="search">
          <span>Find a video</span>
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search titles or channels"
          />
        </label>

        <nav className="menu" aria-label="Video titles">
          {filtered.length === 0 ? (
            <p className="empty-menu">No titles match that search.</p>
          ) : (
            filtered.map((item, index) => (
              <button
                key={item.id}
                className={`menu-item ${selected?.id === item.id ? 'active' : ''}`}
                onClick={() => {
                  setSelectedId(item.id)
                  setSection('overview')
                  setMenuOpen(false)
                }}
              >
                <span className="menu-index">
                  {String(index + 1).padStart(2, '0')}
                </span>
                <span className="menu-text">
                  <strong>{item.title}</strong>
                  <span className="menu-channel">
                    {item.channel || 'Channel pending'}
                  </span>
                  <em>{item.status === 'ready' ? 'Report ready' : 'Awaiting analysis'}</em>
                </span>
              </button>
            ))
          )}
        </nav>

        <form
          className="add-form"
          onSubmit={(event) => {
            event.preventDefault()
            addTitle()
          }}
        >
          <label>
            <span>Add a video title</span>
            <input
              value={draftTitle}
              onChange={(event) => setDraftTitle(event.target.value)}
              placeholder="Paste the next title"
            />
          </label>
          <button type="submit">Add to menu</button>
        </form>
      </aside>

      <main className="workbook">
        <header className="topbar">
          <button
            className="menu-toggle"
            type="button"
            aria-expanded={narrow ? menuOpen : !menuCollapsed}
            aria-controls="video-menu"
            onClick={() => {
              if (narrow) {
                setMenuOpen((open) => !open)
                return
              }
              setMenuCollapsed((collapsed) => !collapsed)
            }}
          >
            {narrow
              ? menuOpen
                ? 'Collapse menu'
                : 'Expand menu'
              : menuCollapsed
                ? 'Expand menu'
                : 'Collapse menu'}
          </button>
          <p>{library.length} title{library.length === 1 ? '' : 's'} in the library</p>
        </header>

        {!selected ? (
          <section className="empty-state">
            <h2>No videos yet</h2>
            <p>Add a title in the left menu to start the library.</p>
          </section>
        ) : selected.status === 'pending' ? (
          <section className="pending-panel">
            <p className="eyebrow">Awaiting analysis</p>
            <h2>{selected.title}</h2>
            <p>
              This title is in the menu. The report pane will fill in after the
              video is analyzed.
            </p>
            <button type="button" onClick={() => removePending(selected.id)}>
              Remove title
            </button>
          </section>
        ) : (
          <ReportView
            video={selected}
            section={section}
            onSectionChange={setSection}
          />
        )}
      </main>
    </div>
  )
}

function ReportView({
  video,
  section,
  onSectionChange,
}: {
  video: VideoReport
  section: SectionId
  onSectionChange: (section: SectionId) => void
}) {
  // only strategies the engine can test get a link; without the engine the library works as before
  const meta = useLoad(api.meta, 'meta')
  const testable = meta.data?.strategies.find((s) => s.video_id === video.id)
  return (
    <article className="report">
      <header className="report-header">
        <p className="eyebrow">Strategy report</p>
        <h2>{video.title}</h2>
        <p className="meta">
          {video.channel} · {video.published} · {video.duration}
        </p>
        <p className="meta">
          {video.views} views · {video.likes} likes · {video.comments} comments
        </p>
        <a href={video.url} target="_blank" rel="noreferrer">
          Open on YouTube
        </a>
        {testable && (
          <a className="backtest-link" href={`#/backtest/${testable.slug}`}>
            Backtest this strategy
          </a>
        )}
        {ACCOUNT_METHODS[video.id] && (
          <a className="backtest-link" href={`#/accounts/${ACCOUNT_METHODS[video.id]}`}>
            Simulate this method
          </a>
        )}
      </header>

      <div className="stat-grid">
        {video.stats.map((stat) => (
          <div key={stat.label} className="stat">
            <strong>{stat.value}</strong>
            <span>{stat.label}</span>
          </div>
        ))}
      </div>

      <div className="verdict">
        <strong>Verdict</strong>
        <p>{video.verdict}</p>
      </div>

      <div className="section-tabs" role="tablist" aria-label="Report sections">
        {SECTIONS.map((item) => (
          <button
            key={item.id}
            role="tab"
            aria-selected={section === item.id}
            className={section === item.id ? 'active' : ''}
            onClick={() => onSectionChange(item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>

      {section === 'overview' && (
        <section className="section">
          <h3>What the video is</h3>
          <p>{video.summary}</p>
          <ul>
            {video.overview.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          <h3>Chapter map</h3>
          <table>
            <thead>
              <tr>
                <th>Time</th>
                <th>Chapter</th>
                <th>What happens</th>
              </tr>
            </thead>
            <tbody>
              {video.chapters.map((chapter) => (
                <tr key={chapter.time}>
                  <td>{chapter.time}</td>
                  <td>{chapter.title}</td>
                  <td>{chapter.detail}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {section === 'strategy' && (
        <section className="section">
          <h3>Strategy definition</h3>
          <p className="definition">{video.strategyDefinition}</p>
          {video.strategySteps.map((step) => (
            <div key={step.title} className="step">
              <h3>{step.title}</h3>
              <p>{step.body}</p>
              {step.rows && (
                <table>
                  <thead>
                    <tr>
                      <th>Rule</th>
                      <th>Condition</th>
                    </tr>
                  </thead>
                  <tbody>
                    {step.rows.map((row) => (
                      <tr key={row.label}>
                        <td>{row.label}</td>
                        <td>{row.value}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          ))}
        </section>
      )}

      {section === 'trade' && (
        <section className="section">
          <h3>Trade lifecycle</h3>
          <table>
            <thead>
              <tr>
                <th>Stage</th>
                <th>Action</th>
                <th>Example from the video</th>
              </tr>
            </thead>
            <tbody>
              {video.tradeExample.map((row) => (
                <tr key={row.stage}>
                  <td>{row.stage}</td>
                  <td>{row.action}</td>
                  <td>{row.example}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <h3>Example vs the independent record</h3>
          <table>
            <thead>
              <tr>
                <th>Item</th>
                <th>Video</th>
                <th>Market record</th>
              </tr>
            </thead>
            <tbody>
              {video.marketTable.map((row) => (
                <tr key={row.item}>
                  <td>{row.item}</td>
                  <td>{row.video}</td>
                  <td>{row.record}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {section === 'factcheck' && (
        <section className="section">
          <h3>Claim checks</h3>
          <table>
            <thead>
              <tr>
                <th>Claim</th>
                <th>Independent check</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {video.factChecks.map((row) => (
                <tr key={row.claim}>
                  <td>{row.claim}</td>
                  <td>{row.check}</td>
                  <td>
                    <span className={`tag ${row.status}`}>
                      {statusLabel(row.status)}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {section === 'risks' && (
        <section className="section">
          <h3>Risks and caveats</h3>
          <ul>
            {video.risks.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          <h3>What the class leaves incomplete</h3>
          <table>
            <thead>
              <tr>
                <th>Gap</th>
                <th>Why it matters</th>
              </tr>
            </thead>
            <tbody>
              {video.gaps.map((row) => (
                <tr key={row.gap}>
                  <td>{row.gap}</td>
                  <td>{row.why}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <h3>Notes</h3>
          <ul>
            {video.notes.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </section>
      )}
    </article>
  )
}
