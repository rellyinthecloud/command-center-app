import { AlertTriangle } from 'lucide-react'

export default function ValidationError({ error, show }: { error: string | null; show: boolean }) {
  if (!error || !show) return null
  return (
    <div className="flex items-center gap-1.5 mono" style={{ color: 'var(--risk-high)', fontSize: '13px' }}>
      <AlertTriangle size={12} />
      {error}
    </div>
  )
}
