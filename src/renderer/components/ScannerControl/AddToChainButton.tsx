import { Link2 } from 'lucide-react'

export default function AddToChainButton({ onClick, disabled }: { onClick: () => void; disabled: boolean }) {
  return (
    <button onClick={onClick} disabled={disabled}
      className="flex items-center gap-1.5 px-3 py-1.5 rounded font-semibold transition-colors disabled:opacity-30 hover:bg-white/10"
      style={{ color: 'var(--text-secondary)', border: '1px solid var(--border)', fontSize: '13px' }} title="Add this scan as a chain step">
      <Link2 size={12} />
      Chain
    </button>
  )
}
