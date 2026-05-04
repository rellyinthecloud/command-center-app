import { Radar, ChevronDown } from 'lucide-react'
import ScanActiveIndicator from './ScanActiveIndicator'

interface ScannerHeaderProps { isRunning: boolean; runningCount: number; expanded: boolean; onToggle: () => void }

export default function ScannerHeader({ isRunning, runningCount, expanded, onToggle }: ScannerHeaderProps) {
  return (
    <button onClick={onToggle} className="flex items-center justify-between px-4 py-2.5 border-b w-full"
      style={{ borderColor: 'var(--border)', background: expanded ? 'linear-gradient(180deg, rgba(0,255,157,0.03) 0%, transparent 100%)' : 'transparent' }}>
      <div className="flex items-center gap-2.5">
        <Radar size={13} style={{ color: 'var(--accent)', filter: 'drop-shadow(0 0 3px rgba(0,255,157,0.4))' }} />
        <span className="font-bold uppercase" style={{ color: 'var(--accent)', fontSize: '12px', fontFamily: 'var(--font-hud)', letterSpacing: '0.12em' }}>
          Scanner
        </span>
        {isRunning && <ScanActiveIndicator count={runningCount} />}
      </div>
      <ChevronDown size={12} style={{ color: 'var(--text-dim)', transform: expanded ? 'rotate(0deg)' : 'rotate(-90deg)', transition: 'transform 0.15s', flexShrink: 0 }} />
    </button>
  )
}
