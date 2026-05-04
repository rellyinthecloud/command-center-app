import { useState } from 'react'
import type { AgentRegistryEntry } from '../../types'
import GroupHeader from './GroupHeader'
import GroupBody from './GroupBody'

export default function AgentGroup({ group, agents, defaultOpen }: { group: string; agents: AgentRegistryEntry[]; defaultOpen: boolean }) {
  const [open, setOpen] = useState(defaultOpen)
  const color = agents[0]?.color ?? 'var(--accent)'
  const runningCount = agents.filter((a) => a.running).length
  const readyCount = agents.filter((a) => a.status === 'healthy' || a.status === 'configured').length
  return (
    <div className="flex flex-col">
      <GroupHeader group={group} color={color} open={open} readyCount={readyCount} totalCount={agents.length} runningCount={runningCount} onClick={() => setOpen(!open)} />
      <GroupBody open={open} agents={agents} />
    </div>
  )
}
