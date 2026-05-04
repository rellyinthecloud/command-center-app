import { Send, Loader2 } from 'lucide-react'

interface RawPromptFormProps { isPending: boolean; onSubmit: (e: React.FormEvent) => void; prompt: string; onPromptChange: (v: string) => void }

export default function RawPromptForm({ isPending, onSubmit, prompt, onPromptChange }: RawPromptFormProps) {
  return (
    <form onSubmit={onSubmit} className="flex items-center gap-2 px-3 py-2.5 border-t flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <span className="mono flex-shrink-0" style={{ color: 'var(--accent)', fontSize: '13px' }}>
        {isPending ? <Loader2 size={12} className="animate-spin" /> : '>'}
      </span>
      <input type="text" value={prompt} onChange={(e) => onPromptChange(e.target.value)}
        placeholder="natural language or tool name..." disabled={isPending} data-command-input="true"
        className="flex-1 bg-transparent outline-none mono placeholder-[var(--text-dim)] min-w-0"
        style={{ color: 'var(--text-primary)', fontSize: '13px' }} />
      <button type="submit" disabled={!prompt.trim() || isPending}
        className="p-1.5 rounded transition-colors disabled:opacity-30 flex-shrink-0 hover:bg-white/10"
        style={{ color: 'var(--accent)' }} aria-label="Send command">
        <Send size={12} />
      </button>
    </form>
  )
}
