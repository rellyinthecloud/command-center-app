import type { CommMessage } from '../../store/useCommsStore'
import MessageLine from './MessageLine'

export default function MessageStream({ messages, endRef }: { messages: CommMessage[]; endRef: React.RefObject<HTMLDivElement> }) {
  return (
    <div className="flex-1 overflow-y-auto px-3 py-2 min-h-0" style={{ background: 'var(--bg-base)' }}>
      {messages.length === 0 ? (
        <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>no messages — send a command to begin</span>
      ) : (
        messages.map((msg) => <MessageLine key={msg.id} msg={msg} />)
      )}
      <div ref={endRef} />
    </div>
  )
}
