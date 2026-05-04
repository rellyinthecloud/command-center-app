import { ChevronRight } from 'lucide-react'

export default function AddToChainButton({ onClick, disabled }: { onClick: () => void; disabled: boolean }) {
  return (
    <button onClick={onClick} disabled={disabled}
      className="flex items-center gap-1.5 px-3 py-2 rounded font-semibold transition-colors disabled:opacity-30 hover:bg-white/10"
      style={{ color: 'var(--text-secondary)', border: '1px solid var(--border)', fontSize: '14px' }}
      title="Add this step to the chain builder">
      <ChevronRight size={13} />
      Chain
    </button>
  )
}
