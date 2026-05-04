import { AlertCircle } from 'lucide-react'

export default function GridError() {
  return (
    <div className="flex items-center gap-2 px-4 py-3" style={{ color: 'var(--risk-high)', fontSize: '13px' }}>
      <AlertCircle size={13} />
      <span className="mono">Registry unavailable — bridge offline?</span>
    </div>
  )
}
