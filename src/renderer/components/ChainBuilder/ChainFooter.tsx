import ChainNameInput from './ChainNameInput'
import ExecuteChainButton from './ExecuteChainButton'

interface ChainFooterProps {
  chainName: string; onNameChange: (v: string) => void; allOnline: boolean
  isPending: boolean; disabled: boolean; onExecute: () => void
}

export default function ChainFooter({ chainName, onNameChange, allOnline, isPending, disabled, onExecute }: ChainFooterProps) {
  return (
    <div className="flex flex-col gap-2 px-3 py-2.5 border-t flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <ChainNameInput value={chainName} onChange={onNameChange} />
      <div className="flex items-center gap-2">
        {!allOnline && <span className="mono flex-1" style={{ color: 'var(--risk-medium)', fontSize: '11px' }}>↑ offline agents auto-start</span>}
        <div className="flex-1" />
        <ExecuteChainButton isPending={isPending} disabled={disabled} onClick={onExecute} />
      </div>
    </div>
  )
}
