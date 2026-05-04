import { Terminal, Link2 } from 'lucide-react'
import type { RightPanel } from './constants'
import ChainCountBadge from './ChainCountBadge'

export default function PanelTab({ id, active, chainCount, onClick }: { id: RightPanel; active: boolean; chainCount: number; onClick: () => void }) {
  return (
    <button onClick={onClick} className="flex-1 flex items-center justify-center gap-1.5 py-2 mono transition-colors"
      style={{ color: active ? 'var(--accent)' : 'var(--text-dim)', borderBottom: active ? '2px solid var(--accent)' : '2px solid transparent', fontSize: '12px', background: 'transparent' }}>
      {id === 'form' ? <><Terminal size={11} /> TOOLS</> : <><Link2 size={11} /> CHAIN<ChainCountBadge count={chainCount} /></>}
    </button>
  )
}
