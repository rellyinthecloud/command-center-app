import { clsx } from 'clsx'
import type { AgentStatus } from '../../types'

interface StatusDotProps { status: AgentStatus; running: boolean; color: string }

export default function StatusDot({ status, running, color }: StatusDotProps) {
  const active = status === 'healthy' && running
  const bg = active ? 'var(--risk-low)' : status === 'configured' ? '#f59e0b' : 'var(--border)'
  const glow = active ? `0 0 4px ${color}80` : status === 'configured' ? '0 0 4px #f59e0b50' : 'none'
  return (
    <div
      aria-label={`status: ${status}`}
      className={clsx('rounded-full flex-shrink-0', active ? 'animate-blink' : '')}
      style={{ width: '6px', height: '6px', background: bg, boxShadow: glow }}
    />
  )
}
