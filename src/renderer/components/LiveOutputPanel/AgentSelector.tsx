import { AGENT_OPTIONS, GROUPS } from './constants'

export default function AgentSelector({ activeAgent, onChange }: { activeAgent: string; onChange: (id: string) => void }) {
  return (
    <select value={activeAgent} onChange={(e) => onChange(e.target.value)}
      className="mono rounded px-3 py-1.5 outline-none border"
      style={{ background: 'var(--bg-elevated)', color: 'var(--text-secondary)', borderColor: 'var(--border)', fontSize: '15px' }}>
      {GROUPS.map((group) => (
        <optgroup key={group} label={`── ${group} ──`}>
          {AGENT_OPTIONS.filter((a) => a.group === group).map((a) => <option key={a.id} value={a.id}>{a.label}</option>)}
        </optgroup>
      ))}
    </select>
  )
}
