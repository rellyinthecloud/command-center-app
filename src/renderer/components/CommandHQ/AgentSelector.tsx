import { ChevronDown } from 'lucide-react'
import { AGENT_GROUPS, AGENT_LABELS } from './constants'

export default function AgentSelector({ activeAgent, isOnline, onChange }: { activeAgent: string; isOnline: boolean; onChange: (id: string) => void }) {
  return (
    <div className="relative flex-shrink-0">
      <select value={activeAgent} onChange={(e) => onChange(e.target.value)}
        className="mono rounded px-2.5 py-1.5 outline-none border appearance-none pr-6"
        style={{ background: 'var(--bg-elevated)', color: isOnline ? 'var(--accent)' : 'var(--risk-high)', borderColor: isOnline ? 'var(--border-bright)' : 'var(--risk-high)', fontSize: '13px' }}>
        {AGENT_GROUPS.map((group) => (
          <optgroup key={group.label} label={`── ${group.label}`}>
            {group.ids.map((id) => <option key={id} value={id}>{AGENT_LABELS[id] ?? id}</option>)}
          </optgroup>
        ))}
      </select>
      <ChevronDown size={10} className="absolute right-2 top-1/2 -translate-y-1/2 pointer-events-none" style={{ color: 'var(--text-dim)' }} />
    </div>
  )
}
