import type { AgentRegistryEntry } from '../../types'
import AgentGroup from './AgentGroup'

export default function GroupList({ groups, groupedAgents }: { groups: string[]; groupedAgents: Record<string, AgentRegistryEntry[]> }) {
  return (
    <>
      {groups.map((group, i) => (
        <div key={group}>
          <AgentGroup group={group} agents={groupedAgents[group] ?? []} defaultOpen={i === 0} />
          {i < groups.length - 1 && <div className="mx-3 border-b" style={{ borderColor: 'var(--border)' }} />}
        </div>
      ))}
    </>
  )
}
