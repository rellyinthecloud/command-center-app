import { Loader2 } from 'lucide-react'

export default function LoadingTools() {
  return (
    <div className="flex items-center gap-2 p-3" style={{ color: 'var(--text-dim)' }}>
      <Loader2 size={13} className="animate-spin" />
      <span className="mono" style={{ fontSize: '13px' }}>Loading tools...</span>
    </div>
  )
}
