import { useCommsStore } from '../../store/useCommsStore'
import { agentColor, agentShort } from './agentData'

export default function CommsHeader({ activeAgent, messageCount }: { activeAgent: string; messageCount: number }) {
  const clearMessages = useCommsStore((s) => s.clearMessages)
  return (
    <div className="flex items-center justify-between px-3 py-1.5 border-b flex-shrink-0"
      style={{ borderColor: 'var(--border)', background: 'var(--bg-elevated)' }}>
      <div className="flex items-center gap-2">
        <span className="mono font-bold" style={{ color: agentColor(activeAgent), fontSize: '12px' }}>#{agentShort(activeAgent)}</span>
        <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '12px' }}>{messageCount} msg</span>
      </div>
      <button onClick={clearMessages} className="mono px-1.5 py-0.5 rounded hover:bg-white/10 transition-colors"
        style={{ color: 'var(--text-dim)', fontSize: '11px', border: '1px solid var(--border)' }}>
        clear
      </button>
    </div>
  )
}
