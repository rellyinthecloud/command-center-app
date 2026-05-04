import { AlertTriangle } from 'lucide-react'

export default function StepError({ error }: { error: string }) {
  return (
    <div className="flex items-center gap-1 mono" style={{ color: 'var(--risk-high)', fontSize: '12px' }}>
      <AlertTriangle size={11} />
      {error}
    </div>
  )
}
