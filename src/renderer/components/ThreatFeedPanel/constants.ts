import type { Severity } from '../../types'

export const SEV_LABEL: Record<Severity, string> = { LOW: 'LOW', MEDIUM: 'MED', HIGH: 'HIGH', CRITICAL: 'CRIT' }
export const SEV_FILTERS: { id: Severity | 'ALL'; label: string }[] = [
  { id: 'ALL', label: 'All' },
  { id: 'LOW', label: 'Low' },
  { id: 'MEDIUM', label: 'Med' },
  { id: 'HIGH', label: 'High' },
  { id: 'CRITICAL', label: 'Crit' },
]
