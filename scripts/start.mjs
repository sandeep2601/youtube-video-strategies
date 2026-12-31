// Starts the backtest engine and the dashboard together. Ctrl+C stops both.
import { spawn } from 'node:child_process'
import { existsSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const engine = join(root, 'engine')
const python = join(
  engine,
  '.venv',
  ...(process.platform === 'win32' ? ['Scripts', 'python.exe'] : ['bin', 'python']),
)

if (!existsSync(python)) {
  console.error('The engine is not set up yet. Run: npm run engine:setup')
  process.exit(1)
}

const children = []
let stopping = false

function stop(code) {
  if (stopping) return
  stopping = true
  for (const child of children) child.kill()
  process.exitCode = code
}

function run(command, args, cwd) {
  const child = spawn(command, args, { cwd, stdio: 'inherit' })
  child.on('exit', (code) => stop(code ?? 0))
  children.push(child)
}

if (process.argv.includes('--test')) {
  run(python, ['-m', 'pytest'], engine)
} else {
  run(
    python,
    ['-m', 'uvicorn', 'backtester.api:app', '--host', '127.0.0.1', '--port', '8010',
      // a long MT5 download can hold the engine for several seconds; do not drop the dashboard's connection
      '--timeout-keep-alive', '75'],
    engine,
  )
  if (!process.argv.includes('--engine-only')) {
    // the dashboard waits for the engine, so its first page never says "not running"
    for (let i = 0; i < 100 && !stopping; i++) {
      const ready = await fetch('http://127.0.0.1:8010/api/health').then((r) => r.ok, () => false)
      if (ready) break
      await new Promise((resolve) => setTimeout(resolve, 200))
    }
    if (!stopping) run(process.execPath, [join(root, 'node_modules', 'vite', 'bin', 'vite.js')], root)
  }
}

process.on('SIGINT', () => stop(0))
process.on('SIGTERM', () => stop(0))
