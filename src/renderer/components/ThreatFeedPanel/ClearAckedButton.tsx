import { Trash2 } from 'lucide-react'

export default function ClearAckedButton({ count, clearing, onClear }: { count: number; clearing: boolean; onClear: () => void }) {
  if (count === 0) return null
  return (
    <button disabled={clearing} onClick={onClear} title={`Clear ${count} acknowledged`}
      className="flex items-center gap-1.5 px-2.5 py-1 rounded transition-colors hover:bg-red-900/20 disabled:opacity-30 mono"
      style={{ color: 'var(--text-dim)', border: '1px solid var(--border)', fontSize: '13px' }}>
      <Trash2 size={11} />
      {count}
    </button>
  )
}
