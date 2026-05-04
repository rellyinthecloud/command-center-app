import { Terminal } from 'lucide-react'
import ProcessingPulse from './ProcessingPulse'
import AgentSelector from './AgentSelector'
import OfflineBadge from './OfflineBadge'

interface HQHeaderProps { isPending: boolean; activeAgent: string; isOnline: boolean; onAgentChange: (id: string) => void }

export default function HQHeader({ isPending, activeAgent, isOnline, onAgentChange }: HQHeaderProps) {
  return (
    <div className="flex items-center gap-3 px-4 py-3 border-b flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <Terminal size={14} style={{ color: 'var(--accent)' }} />
      <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '15px' }}>Command HQ</span>
      {isPending && <ProcessingPulse />}
      <div className="flex-1" />
      <AgentSelector activeAgent={activeAgent} isOnline={isOnline} onChange={onAgentChange} />
      {!isOnline && <OfflineBadge />}
    </div>
  )
}
