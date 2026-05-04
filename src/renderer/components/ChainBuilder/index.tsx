import { useState } from 'react'
import { AnimatePresence } from 'framer-motion'
import { useRunChain, useAgents } from '../../api/eventBridge'
import type { ChainStep, ChainStepResult, ChainFailureAction } from '../../types'
import ChainHeader from './ChainHeader'
import StepCard from './StepCard'
import StepConnector from './StepConnector'
import EmptyChain from './EmptyChain'
import ChainFooter from './ChainFooter'

export interface ChainBuilderProps {
  steps: ChainStep[]
  onStepsChange: (steps: ChainStep[]) => void
}

export default function ChainBuilder({ steps, onStepsChange }: ChainBuilderProps) {
  const [chainName, setChainName] = useState('')
  const [lastResult, setLastResult] = useState<ChainStepResult[]>([])
  const { mutate: runChain, isPending } = useRunChain()
  const { data: agents = [] } = useAgents()

  const agentMap = Object.fromEntries(agents.map((a) => [a.agent_id, a]))
  const allOnline = steps.every((s) => agentMap[s.agent_id]?.status === 'healthy')

  const removeStep = (i: number) => onStepsChange(steps.filter((_, idx) => idx !== i))
  const moveStep = (i: number, dir: -1 | 1) => {
    const next = [...steps]
    const j = i + dir
    if (j < 0 || j >= next.length) return
    ;[next[i], next[j]] = [next[j], next[i]]
    onStepsChange(next)
  }
  const setFailure = (i: number, v: ChainFailureAction) =>
    onStepsChange(steps.map((s, idx) => (idx === i ? { ...s, on_failure: v } : s)))

  const handleExecute = () => {
    if (steps.length === 0 || isPending) return
    setLastResult([])
    runChain({ steps, name: chainName || undefined }, { onSuccess: (data) => setLastResult(data.steps) })
  }

  return (
    <div className="flex flex-col h-full overflow-hidden">
      <ChainHeader stepCount={steps.length} onClear={() => { onStepsChange([]); setLastResult([]) }} />
      <div className="flex-1 overflow-y-auto p-2 flex flex-col gap-0">
        <AnimatePresence mode="popLayout">
          {steps.length === 0 ? (
            <EmptyChain />
          ) : (
            steps.map((step, i) => (
              <div key={`${step.agent_id}-${step.tool}-${i}`}>
                <StepCard step={step} index={i} total={steps.length} result={lastResult[i]}
                  onRemove={() => removeStep(i)} onMove={(dir) => moveStep(i, dir)} onFailureChange={(v) => setFailure(i, v)} />
                {i < steps.length - 1 && <StepConnector failure={step.on_failure} />}
              </div>
            ))
          )}
        </AnimatePresence>
      </div>
      {steps.length > 0 && (
        <ChainFooter chainName={chainName} onNameChange={setChainName} allOnline={allOnline}
          isPending={isPending} disabled={isPending || steps.length === 0} onExecute={handleExecute} />
      )}
    </div>
  )
}

export type { ChainStep }
