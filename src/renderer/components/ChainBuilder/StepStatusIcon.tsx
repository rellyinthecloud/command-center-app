import { Loader2, CheckCircle, XCircle, ArrowUpCircle, SkipForward } from 'lucide-react'
import type { ChainStepResult } from '../../types'

export default function StepStatusIcon({ status }: { status: ChainStepResult['status'] | undefined }) {
  if (!status || status === 'pending') return null
  if (status === 'running')   return <Loader2 size={12} className="animate-spin" style={{ color: 'var(--accent)' }} />
  if (status === 'success')   return <CheckCircle size={12} style={{ color: 'var(--risk-low)' }} />
  if (status === 'failed')    return <XCircle size={12} style={{ color: 'var(--risk-high)' }} />
  if (status === 'escalated') return <ArrowUpCircle size={12} style={{ color: 'var(--risk-medium)' }} />
  if (status === 'skipped')   return <SkipForward size={12} style={{ color: 'var(--text-dim)' }} />
  return null
}
