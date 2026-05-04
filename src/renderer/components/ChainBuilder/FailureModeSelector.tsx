import type { ChainFailureAction } from '../../types'
import { FAILURE_OPTS } from './constants'
import FailureModeOption from './FailureModeOption'

export default function FailureModeSelector({ current, onChange }: { current: ChainFailureAction; onChange: (v: ChainFailureAction) => void }) {
  return (
    <div className="flex items-center gap-1">
      <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '10px', letterSpacing: '0.06em' }}>ON FAIL</span>
      {FAILURE_OPTS.map((opt) => <FailureModeOption key={opt.value} opt={opt} active={current === opt.value} onSelect={() => onChange(opt.value)} />)}
    </div>
  )
}
