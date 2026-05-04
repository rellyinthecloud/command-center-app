import { Send } from 'lucide-react'

export default function SendButton({ disabled }: { disabled: boolean }) {
  return (
    <button type="submit" disabled={disabled} className="p-2 rounded transition-colors disabled:opacity-30"
      style={{ color: 'var(--accent)' }} aria-label="Send command">
      <Send size={14} />
    </button>
  )
}
