import { motion } from 'framer-motion'
import type { ChainStep, ChainStepResult, ChainFailureAction } from '../../types'
import { FAILURE_OPTS } from './constants'
import StepNumber from './StepNumber'
import StepStatusIcon from './StepStatusIcon'
import StepToolLabel from './StepToolLabel'
import StepAgentBadge from './StepAgentBadge'
import StepNav from './StepNav'
import RemoveStepButton from './RemoveStepButton'
import PromptPreview from './PromptPreview'
import FailureModeSelector from './FailureModeSelector'
import StepOutput from './StepOutput'
import StepError from './StepError'

interface StepCardProps {
  step: ChainStep; index: number; total: number; result?: ChainStepResult
  onRemove: () => void; onMove: (dir: -1 | 1) => void; onFailureChange: (v: ChainFailureAction) => void
}

export default function StepCard({ step, index, total, result, onRemove, onMove, onFailureChange }: StepCardProps) {
  const failureColor = FAILURE_OPTS.find((o) => o.value === step.on_failure)?.color ?? 'var(--border)'
  const borderColor = result?.status === 'failed' ? 'var(--risk-high)' : result?.status === 'success' ? 'var(--risk-low)' : failureColor
  return (
    <motion.div layout initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, height: 0 }}
      className="flex flex-col gap-1.5 p-2.5 rounded"
      style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderLeft: `2px solid ${borderColor}` }}>
      <div className="flex items-center gap-1.5">
        <StepNumber index={index} />
        <StepStatusIcon status={result?.status} />
        <StepToolLabel tool={step.tool} />
        <StepAgentBadge agentId={step.agent_id} />
        <StepNav index={index} total={total} onMove={onMove} />
        <RemoveStepButton onRemove={onRemove} />
      </div>
      <PromptPreview prompt={step.prompt} />
      <FailureModeSelector current={step.on_failure} onChange={onFailureChange} />
      {result?.output && <StepOutput output={result.output} />}
      {result?.error && <StepError error={result.error} />}
    </motion.div>
  )
}
