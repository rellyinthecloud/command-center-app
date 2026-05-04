import { Loader2, RefreshCw, Zap } from 'lucide-react'
import AgentCounter from './AgentCounter'
import RunningBadge from './RunningBadge'

interface GridHeaderProps {
  isLoading: boolean; isError: boolean; onRetry: () => void
  readyCount: number; totalCount: number; runningCount: number
}

export default function GridHeader({ isLoading, isError, onRetry, readyCount, totalCount, runningCount }: GridHeaderProps) {
  return (
    <div className="flex items-center justify-between px-4 py-3 border-b flex-shrink-0"
      style={{ borderColor: 'var(--border)', background: 'linear-gradient(180deg, rgba(0,255,157,0.04) 0%, transparent 100%)' }}>
      <div className="flex items-center gap-2">
        <Zap size={14} style={{ color: 'var(--accent)', filter: 'drop-shadow(0 0 4px rgba(0,255,157,0.5))' }} />
        <span className="font-bold tracking-widest uppercase"
          style={{ color: 'var(--accent)', fontSize: '13px', fontFamily: 'var(--font-hud)', letterSpacing: '0.15em' }}>
          Agent Grid
        </span>
      </div>
      <div className="flex items-center gap-2">
        {isLoading && <Loader2 size={12} className="animate-spin" style={{ color: 'var(--text-dim)' }} />}
        {isError && (
          <button onClick={onRetry} aria-label="Retry loading registry"
            className="p-1 rounded hover:bg-white/10 transition-colors" style={{ color: 'var(--risk-high)' }}>
            <RefreshCw size={12} />
          </button>
        )}
        <AgentCounter ready={readyCount} total={totalCount} />
        <RunningBadge count={runningCount} />
      </div>
    </div>
  )
}
