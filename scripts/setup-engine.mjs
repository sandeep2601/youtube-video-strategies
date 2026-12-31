// Creates the engine's Python environment. Safe to run again.
import { spawnSync } from 'node:child_process'
import { existsSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const engine = join(dirname(fileURLToPath(import.meta.url)), '..', 'engine')
const windows = process.platform === 'win32'
const python = join(engine, '.venv', ...(windows ? ['Scripts', 'python.exe'] : ['bin', 'python']))

function run(command, args) {
  const result = spawnSync(command, args, { cwd: engine, stdio: 'inherit' })
  if (result.error || result.status !== 0) {
    console.error(result.error?.message ?? `${command} stopped with code ${result.status}`)
    process.exit(1)
  }
}

if (!existsSync(python)) run(windows ? 'python' : 'python3', ['-m', 'venv', '.venv'])
run(python, ['-m', 'pip', 'install', '--disable-pip-version-check', '-r', 'requirements.txt'])
console.log('The engine is ready. Start everything with: npm start')
