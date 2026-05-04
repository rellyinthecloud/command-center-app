import { ArrowUpCircle, SkipForward, Minus } from 'lucide-react'
import type { ChainFailureAction } from '../../types'
import { FAILURE_OPTS } from './constants'

type FailureOpt = typeof FAILURE_OPTS[0]

const FAILURE_ICONS: Record<ChainFailureAction, React.ReactNode> = {
  escalate: <ArrowUpCircle size={11} />,
  skip:     <SkipForward size={11} />,
  stop:     <Minus size={11} />,
}

export default function FailureModeOption({ opt, active, onSelect }: { opt: FailureOpt; active: boolean; onSelect: () => void }) {
  return (
    <button onClick={onSelect} className="flex items-center gap-1 px-1.5 py-0.5 rounded transition-colors"
      style={{ color: active ? opt.color : 'var(--text-dim)', background: active ? `${opt.color}18` : 'transparent', border: `1px solid ${active ? opt.color : 'var(--border)'}`, fontSize: '10px' }}>
      {FAILURE_ICONS[opt.value]}
      <span className="mono">{opt.label}</span>
    </button>
  )
}
