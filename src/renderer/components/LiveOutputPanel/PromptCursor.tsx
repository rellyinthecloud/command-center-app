import { Loader2 } from 'lucide-react'

export default function PromptCursor({ isPending }: { isPending: boolean }) {
  return (
    <span className="mono flex-shrink-0" style={{ color: 'var(--accent)', fontSize: '15px' }}>
      {isPending ? <Loader2 size={12} className="animate-spin" /> : '>'}
    </span>
  )
}
