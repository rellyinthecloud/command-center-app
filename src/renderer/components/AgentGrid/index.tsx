import { useAgentRegistry } from '../../api/eventBridge'
import type { AgentRegistryEntry } from '../../types'
import GridHeader from './GridHeader'
import GridError from './GridError'
import GroupList from './GroupList'

export default function AgentGrid() {
  const { data: registry, isLoading, isError, refetch } = useAgentRegistry()

  const agents = registry?.agents ?? []
  const groups = registry?.groups ?? []

  const totalRunning = agents.filter((a) => a.running).length
  const totalReady = agents.filter((a) => a.status === 'healthy' || a.status === 'configured').length

  const groupedAgents: Record<string, AgentRegistryEntry[]> = {}
  for (const agent of agents) {
    if (!groupedAgents[agent.group]) groupedAgents[agent.group] = []
    groupedAgents[agent.group].push(agent)
  }

  return (
    <div className="hud-panel flex flex-col h-full overflow-hidden">
      <GridHeader isLoading={isLoading} isError={isError} onRetry={refetch} readyCount={totalReady} totalCount={agents.length} runningCount={totalRunning} />
      <div className="flex-1 overflow-y-auto py-1">
        {isError && <GridError />}
        <GroupList groups={groups} groupedAgents={groupedAgents} />
      </div>
    </div>
  )
}
