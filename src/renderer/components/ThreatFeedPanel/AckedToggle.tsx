import { Eye, EyeOff } from 'lucide-react'

export default function AckedToggle({ showAcked, onToggle }: { showAcked: boolean; onToggle: () => void }) {
  return (
    <button onClick={onToggle} title={showAcked ? 'Hide acknowledged' : 'Show acknowledged'}
      className="p-1.5 rounded transition-colors hover:bg-white/10" style={{ color: showAcked ? 'var(--risk-low)' : 'var(--text-dim)' }}>
      {showAcked ? <Eye size={13} /> : <EyeOff size={13} />}
    </button>
  )
}
