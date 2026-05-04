import { Play, Square, Loader2 } from 'lucide-react'

interface AgentControlsProps {
  agentId: string
  running: boolean
  reachable: boolean
  configured: boolean
  busy: boolean
  onStart: (id: string) => void
  onStop: (id: string) => void
}

export default function AgentControls({ agentId, running, reachable, configured, busy, onStart, onStop }: AgentControlsProps) {
  if (busy) return <Loader2 size={12} className="animate-spin flex-shrink-0" style={{ color: 'var(--accent)' }} />
  if (running) {
    return (
      <button onClick={(e) => { e.stopPropagation(); onStop(agentId) }} aria-label="Stop agent"
        className="p-1 rounded hover:bg-red-900/30 transition-colors flex-shrink-0" style={{ color: 'var(--risk-high)' }}>
        <Square size={11} />
      </button>
    )
  }
  if (reachable) {
    return (
      <button onClick={(e) => { e.stopPropagation(); onStart(agentId) }} aria-label="Start agent"
        className="p-1 rounded hover:bg-white/10 transition-colors flex-shrink-0" style={{ color: configured ? '#f59e0b' : 'var(--risk-low)' }}>
        <Play size={11} />
      </button>
    )
  }
  return null
}
