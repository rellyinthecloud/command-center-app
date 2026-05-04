import type { ChainFailureAction } from '../../types'

export default function StepConnector({ failure }: { failure: ChainFailureAction }) {
  const color = failure === 'stop' ? 'var(--risk-high)' : failure === 'escalate' ? 'var(--risk-medium)' : 'var(--accent)'
  const label = failure === 'stop' ? 'STOP' : failure === 'escalate' ? 'ESC' : 'SKIP'
  return (
    <div className="flex items-center pl-4 py-0.5" style={{ gap: '4px' }}>
      <div className="flex-shrink-0" style={{ width: '1px', height: '10px', background: color, opacity: 0.5 }} />
      <span className="mono flex-shrink-0" style={{ color, fontSize: '9px', opacity: 0.6, letterSpacing: '0.05em' }}>{label}</span>
    </div>
  )
}
