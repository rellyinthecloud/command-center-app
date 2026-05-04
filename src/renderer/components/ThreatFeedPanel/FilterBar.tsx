import type { Severity } from '../../types'
import { SEV_FILTERS } from './constants'
import FilterTab from './FilterTab'
import AckedToggle from './AckedToggle'
import ClearAckedButton from './ClearAckedButton'

interface FilterBarProps {
  sevFilter: Severity | 'ALL'; showAcked: boolean; ackedCount: number; clearing: boolean
  onSevChange: (f: Severity | 'ALL') => void; onAckedToggle: () => void; onClearAcked: () => void
}

export default function FilterBar({ sevFilter, showAcked, ackedCount, clearing, onSevChange, onAckedToggle, onClearAcked }: FilterBarProps) {
  return (
    <div className="flex items-center gap-2 px-4 py-2.5 border-b flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <div className="flex gap-1 flex-1">
        {SEV_FILTERS.map((f) => <FilterTab key={f.id} id={f.id} label={f.label} active={sevFilter === f.id} onClick={() => onSevChange(f.id)} />)}
      </div>
      <AckedToggle showAcked={showAcked} onToggle={onAckedToggle} />
      <ClearAckedButton count={ackedCount} clearing={clearing} onClear={onClearAcked} />
    </div>
  )
}
