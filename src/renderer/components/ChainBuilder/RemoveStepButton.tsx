import { Trash2 } from 'lucide-react'

export default function RemoveStepButton({ onRemove }: { onRemove: () => void }) {
  return (
    <button onClick={onRemove} className="p-0.5 rounded hover:bg-red-900/30 transition-colors flex-shrink-0" style={{ color: 'var(--text-dim)' }} aria-label="Remove step">
      <Trash2 size={10} />
    </button>
  )
}
