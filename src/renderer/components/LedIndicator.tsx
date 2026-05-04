import { motion } from 'framer-motion'

interface LedIndicatorProps {
  status: 'online' | 'offline' | 'warning' | 'critical' | 'standby'
  label?: string
  size?: 'sm' | 'md' | 'lg'
  pulse?: boolean
}

const STATUS_COLORS = {
  online:   '#00ff9d',
  offline:  '#4a5568',
  warning:  '#ff9800',
  critical: '#ff1744',
  standby:  '#7c6fef',
}

const STATUS_LABELS = {
  online:   'ONLINE',
  offline:  'OFFLINE',
  warning:  'WARNING',
  critical: 'CRITICAL',
  standby:  'STANDBY',
}

export default function LedIndicator({ status, label, size = 'md', pulse = true }: LedIndicatorProps) {
  const color = STATUS_COLORS[status]
  const sizes = {
    sm: { dot: 6, glow: 10 },
    md: { dot: 10, glow: 16 },
    lg: { dot: 14, glow: 22 },
  }
  const s = sizes[size]

  return (
    <div className="flex items-center gap-2">
      <div className="relative">
        {/* Glow ring */}
        {pulse && status === 'online' && (
          <motion.div
            animate={{ opacity: [0.4, 0.8, 0.4] }}
            transition={{ duration: 2, repeat: Infinity, ease: 'easeInOut' }}
            className="absolute rounded-full"
            style={{
              width: s.glow,
              height: s.glow,
              top: -(s.glow - s.dot) / 2,
              left: -(s.glow - s.dot) / 2,
              background: color,
              filter: `blur(4px)`,
            }}
          />
        )}
        <div
          className="rounded-full relative"
          style={{
            width: s.dot,
            height: s.dot,
            background: color,
            boxShadow: `0 0 ${s.dot}px ${color}66`,
          }}
        />
      </div>
      <span className="mono tracking-widest font-bold" style={{ color, fontSize: size === 'sm' ? '12px' : '14px' }}>
        {label ?? STATUS_LABELS[status]}
      </span>
    </div>
  )
}
