import AgentSelector from './AgentSelector'
import PromptInput from './PromptInput'
import SendButton from './SendButton'

interface CommandBarProps {
  activeAgent: string; onAgentChange: (id: string) => void; prompt: string; onPromptChange: (v: string) => void
  isPending: boolean; onSubmit: (e: React.FormEvent) => void
}

export default function CommandBar({ activeAgent, onAgentChange, prompt, onPromptChange, isPending, onSubmit }: CommandBarProps) {
  return (
    <form onSubmit={onSubmit} className="flex items-center gap-4 px-5 py-4 border-t flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <span style={{ color: 'var(--accent)', fontFamily: 'var(--font-mono)', fontSize: '15px' }}>▶</span>
      <AgentSelector activeAgent={activeAgent} onChange={onAgentChange} />
      <PromptInput value={prompt} onChange={onPromptChange} disabled={isPending} />
      <SendButton disabled={!prompt.trim() || isPending} />
    </form>
  )
}
