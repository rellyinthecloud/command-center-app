import { ChevronDown } from 'lucide-react'
import RunningBadge from './RunningBadge'

interface GroupHeaderProps {
  group: string; color: string; open: boolean
  readyCount: number; totalCount: number; runningCount: number; onClick: () => void
}

export default function GroupHeader({ group, color, open, readyCount, totalCount, runningCount, onClick }: GroupHeaderProps) {
  return (
    <button onClick={onClick}
      className="w-full flex items-center gap-2 px-3 py-2 text-left hover:bg-white/5 transition-colors"
      style={{ borderLeft: `2px solid ${open ? color : 'transparent'}`, transition: 'border-color 0.15s' }}>
      <span className="font-bold tracking-widest uppercase flex-1"
        style={{ color, fontSize: '11px', letterSpacing: '0.12em', fontFamily: 'var(--font-hud)' }}>
        {group}
      </span>
      <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '11px' }}>{readyCount}/{totalCount}</span>
      <RunningBadge count={runningCount} />
      <ChevronDown size={11} style={{ color: 'var(--text-dim)', transform: open ? 'rotate(0deg)' : 'rotate(-90deg)', transition: 'transform 0.15s', flexShrink: 0 }} />
    </button>
  )
}
