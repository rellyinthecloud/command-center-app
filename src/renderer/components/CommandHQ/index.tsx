import { useState } from 'react'
import { useAppStore } from '../../store/useAppStore'
import { useAgents, useRunCommand } from '../../api/eventBridge'
import type { ChainStep } from '../ChainBuilder'
import type { RightPanel } from './constants'
import HQHeader from './HQHeader'
import CommsColumn from './CommsColumn'
import RightSidebar from './RightSidebar'

interface CommandHQProps {
  chainSteps: ChainStep[]
  onChainStepsChange: (steps: ChainStep[]) => void
}

export default function CommandHQ({ chainSteps, onChainStepsChange }: CommandHQProps) {
  const { activeAgent, setActiveAgent } = useAppStore()
  const { data: agents = [] } = useAgents()
  const { mutate: run, isPending } = useRunCommand()
  const [rightPanel, setRightPanel] = useState<RightPanel>('form')
  const [rawPrompt, setRawPrompt] = useState('')

  const agentMap = Object.fromEntries(agents.map((a) => [a.agent_id, a]))
  const isOnline = agentMap[activeAgent]?.status === 'healthy'

  const handleAddToChain = (step: { agent_id: string; tool: string; params: Record<string, string>; prompt: string }) => {
    onChainStepsChange([...chainSteps, { ...step, on_failure: 'escalate' }])
    setRightPanel('chain')
  }

  const handleRawSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!rawPrompt.trim() || isPending) return
    run({ agent_id: activeAgent, prompt: rawPrompt.trim() })
    setRawPrompt('')
  }

  return (
    <div className="hud-panel flex flex-col h-full overflow-hidden">
      <HQHeader isPending={isPending} activeAgent={activeAgent} isOnline={isOnline} onAgentChange={setActiveAgent} />
      <div className="flex flex-1 min-h-0 overflow-hidden">
        <CommsColumn activeAgent={activeAgent} isPending={isPending} rawPrompt={rawPrompt} onPromptChange={setRawPrompt} onSubmit={handleRawSubmit} />
        <RightSidebar rightPanel={rightPanel} chainSteps={chainSteps} chainCount={chainSteps.length} activeAgent={activeAgent} isOnline={isOnline}
          onChainStepsChange={onChainStepsChange} onAddToChain={handleAddToChain} onPanelChange={setRightPanel} />
      </div>
    </div>
  )
}
