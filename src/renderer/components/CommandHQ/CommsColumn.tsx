import AgentComms from '../AgentComms'
import RawPromptForm from './RawPromptForm'

interface CommsColumnProps { activeAgent: string; isPending: boolean; rawPrompt: string; onPromptChange: (v: string) => void; onSubmit: (e: React.FormEvent) => void }

export default function CommsColumn({ activeAgent, isPending, rawPrompt, onPromptChange, onSubmit }: CommsColumnProps) {
  return (
    <div className="flex flex-col flex-1 min-w-0 min-h-0">
      <div className="flex-1 min-h-0 overflow-hidden">
        <AgentComms activeAgent={activeAgent} />
      </div>
      <RawPromptForm isPending={isPending} onSubmit={onSubmit} prompt={rawPrompt} onPromptChange={onPromptChange} />
    </div>
  )
}
