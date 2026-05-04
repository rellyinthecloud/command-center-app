import { Trash2 } from 'lucide-react'

export default function ClearButton({ onClick }: { onClick: () => void }) {
  return (
    <button onClick={onClick} className="hover:text-red-400 transition-colors p-1" style={{ color: 'var(--text-dim)' }} title="Clear output" aria-label="Clear output">
      <Trash2 size={14} />
    </button>
  )
}
