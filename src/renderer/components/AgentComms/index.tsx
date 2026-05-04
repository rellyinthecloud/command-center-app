import { useRef, useEffect, useMemo } from 'react'
import { useCommsStore } from '../../store/useCommsStore'
import CommsHeader from './CommsHeader'
import MessageStream from './MessageStream'

interface AgentCommsProps {
  activeAgent: string
  maxMessages?: number
}

export default function AgentComms({ activeAgent, maxMessages = 500 }: AgentCommsProps) {
  const messages = useCommsStore((s) => s.messages)
  const endRef = useRef<HTMLDivElement>(null)

  const visible = useMemo(() => messages.slice(-maxMessages), [messages, maxMessages])

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages.length])

  return (
    <div className="flex flex-col h-full overflow-hidden">
      <CommsHeader activeAgent={activeAgent} messageCount={messages.length} />
      <MessageStream messages={visible} endRef={endRef} />
    </div>
  )
}
