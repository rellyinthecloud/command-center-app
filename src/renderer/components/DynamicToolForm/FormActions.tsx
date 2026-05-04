import ExecuteButton from './ExecuteButton'
import AddToChainButton from './AddToChainButton'

interface FormActionsProps {
  isPending: boolean; agentOnline: boolean; hasError: boolean; hasTool: boolean
  onExecute: () => void; onAddToChain?: () => void; showAddToChain: boolean
}

export default function FormActions({ isPending, agentOnline, hasError, hasTool, onExecute, onAddToChain, showAddToChain }: FormActionsProps) {
  return (
    <div className="flex items-center gap-2">
      <ExecuteButton isPending={isPending} disabled={isPending || !agentOnline || hasError} onClick={onExecute} />
      {showAddToChain && onAddToChain && <AddToChainButton onClick={onAddToChain} disabled={!hasTool || hasError} />}
    </div>
  )
}
