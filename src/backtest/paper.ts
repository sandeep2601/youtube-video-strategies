import type { PaperCard } from './api'

export const PAPER_STATUS: Record<PaperCard['status'], string> = {
  running: 'Running',
  stopping: 'Stopping',
  stopped: 'Stopped',
  ended: 'Ended',
}
