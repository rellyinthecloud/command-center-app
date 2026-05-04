import type { ChainFailureAction } from '../../types'

export const FAILURE_OPTS: { value: ChainFailureAction; label: string; color: string }[] = [
  { value: 'escalate', label: 'Escalate', color: 'var(--risk-medium)' },
  { value: 'skip',     label: 'Skip',     color: 'var(--accent)' },
  { value: 'stop',     label: 'Stop',     color: 'var(--risk-high)' },
]
