import { useState } from 'react'
import { useStartAgent, useStopAgent } from '../../api/eventBridge'
import type { AgentRegistryEntry } from '../../types'
import StatusDot from './StatusDot'
import AgentName from './AgentName'
import ToolBadge from './ToolBadge'
import PortBadge from './PortBadge'
import AgentControls from './AgentControls'

export default function AgentRow({ agent }: { agent: AgentRegistryEntry }) {
  const { mutate: start, isPending: starting } = useStartAgent()
  const { mutate: stop, isPending: stopping } = useStopAgent()
  const [expanded, setExpanded] = useState(false)

  const healthy = agent.status === 'healthy'
  const configured = agent.status === 'configured'
  const reachable = healthy || configured

  return (
    <div className="flex flex-col">
      <div
        role="button" tabIndex={0} aria-expanded={expanded}
        className="flex items-center gap-2 px-3 py-2 rounded cursor-pointer hover:bg-white/5 transition-colors"
        onClick={() => setExpanded(!expanded)}
        onKeyDown={(e) => e.key === 'Enter' && setExpanded(!expanded)}
      >
        <StatusDot status={agent.status} running={agent.running} color={agent.color} />
        <AgentName name={agent.name} reachable={reachable} />
        <ToolBadge count={agent.tool_count} />
        <PortBadge port={agent.port} />
        <AgentControls agentId={agent.agent_id} running={agent.running} reachable={reachable} configured={configured}
          busy={starting || stopping} onStart={start} onStop={stop} />
      </div>
    </div>
  )
}
