import { useState, useRef, useEffect } from 'react'
import { useAppStore } from '../../store/useAppStore'
import { useRunCommand } from '../../api/eventBridge'
import OutputHeader from './OutputHeader'
import OutputDisplay from './OutputDisplay'
import CommandBar from './CommandBar'

export default function LiveOutputPanel() {
  const { liveOutput, clearLiveOutput, activeAgent, setActiveAgent } = useAppStore()
  const [prompt, setPrompt] = useState('')
  const endRef = useRef<HTMLDivElement>(null)
  const { mutate: run, isPending } = useRunCommand()

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [liveOutput])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!prompt.trim() || isPending) return
    clearLiveOutput()
    run({ agent_id: activeAgent, prompt: prompt.trim() })
    setPrompt('')
  }

  return (
    <div className="hud-panel flex flex-col h-full overflow-hidden">
      <OutputHeader isPending={isPending} onClear={clearLiveOutput} />
      <OutputDisplay output={liveOutput} endRef={endRef} />
      <CommandBar activeAgent={activeAgent} onAgentChange={setActiveAgent} prompt={prompt} onPromptChange={setPrompt} isPending={isPending} onSubmit={handleSubmit} />
    </div>
  )
}
