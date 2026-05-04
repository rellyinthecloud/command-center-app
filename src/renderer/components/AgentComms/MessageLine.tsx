import { motion } from 'framer-motion'
import type { CommMessage } from '../../store/useCommsStore'
import { agentColor, agentShort, fmtTime } from './agentData'

export default function MessageLine({ msg }: { msg: CommMessage }) {
  const color = agentColor(msg.agent_id)
  const name  = agentShort(msg.agent_id)

  if (msg.role === 'system') {
    return (
      <div className="flex items-center gap-2 py-0.5 select-none">
        <span className="mono flex-shrink-0" style={{ color: 'var(--text-dim)', fontSize: '12px', minWidth: '62px' }}>{fmtTime(msg.ts)}</span>
        <span className="mono flex-1 truncate" style={{ color: 'var(--text-dim)', fontSize: '12px', opacity: 0.6 }}>── {msg.content} ──</span>
      </div>
    )
  }

  const lines = msg.content.split('\n').filter((l) => l.length > 0)

  return (
    <div className="py-0.5 group">
      <div className="flex items-start gap-0" style={{ fontFamily: 'var(--font-mono)', fontSize: '13px', lineHeight: 1.55 }}>
        <span className="flex-shrink-0 opacity-50 select-none" style={{ color: 'var(--text-dim)', minWidth: '62px' }}>{fmtTime(msg.ts)}</span>
        <span className="flex-shrink-0 font-bold select-none" style={{ color, minWidth: '52px', paddingRight: '6px' }}>
          {msg.role === 'user' ? '>' : ''}{name}
        </span>
        <span className="flex-1 min-w-0 break-words"
          style={{ color: msg.error ? 'var(--risk-high)' : msg.role === 'user' ? 'var(--text-primary)' : 'var(--text-secondary)', whiteSpace: 'pre-wrap' }}>
          {lines[0] ?? ''}
          {msg.streaming && lines.length <= 1 && (
            <motion.span animate={{ opacity: [1, 0] }} transition={{ duration: 0.6, repeat: Infinity, repeatType: 'reverse' }} style={{ color, marginLeft: '1px' }}>▌</motion.span>
          )}
        </span>
      </div>
      {lines.slice(1).map((line, i) => (
        <div key={i} className="flex items-start gap-0" style={{ fontFamily: 'var(--font-mono)', fontSize: '13px', lineHeight: 1.55 }}>
          <span style={{ minWidth: '62px' }} />
          <span style={{ minWidth: '52px', paddingRight: '6px' }} />
          <span className="flex-1 min-w-0 break-words"
            style={{ color: msg.error ? 'var(--risk-high)' : 'var(--text-secondary)', whiteSpace: 'pre-wrap' }}>
            {line}
            {msg.streaming && i === lines.length - 2 && (
              <motion.span animate={{ opacity: [1, 0] }} transition={{ duration: 0.6, repeat: Infinity, repeatType: 'reverse' }} style={{ color, marginLeft: '1px' }}>▌</motion.span>
            )}
          </span>
        </div>
      ))}
    </div>
  )
}
