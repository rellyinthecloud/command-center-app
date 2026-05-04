import { motion } from 'framer-motion'
import type { LucideIcon } from 'lucide-react'

interface StatCardProps {
  icon: LucideIcon
  label: string
  value: string | number
  subtext?: string
  color?: string
  trend?: { direction: 'up' | 'down'; value: string }
  delay?: number
  children?: React.ReactNode
}

export default function StatCard({ icon: Icon, label, value, subtext, color = 'var(--accent)', trend, delay = 0, children }: StatCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12, scale: 0.96 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ delay, duration: 0.35, ease: [0.4, 0, 0.2, 1] }}
      className="hud-panel flex items-center gap-4 px-5 py-4"
    >
      {/* Icon */}
      <div
        className="flex items-center justify-center w-12 h-12 rounded"
        style={{
          background: `${color}15`,
          border: `1px solid ${color}30`,
          boxShadow: `0 0 20px ${color}10`,
        }}
      >
        <Icon size={22} style={{ color }} />
      </div>

      {/* Value + label */}
      <div className="flex flex-col flex-1 min-w-0 gap-1">
        <span className="mono truncate" style={{ color: 'var(--text-dim)', fontSize: '14px', letterSpacing: '0.08em' }}>
          {label}
        </span>
        <div className="flex items-baseline gap-2">
          <span
            className="font-bold"
            style={{ color, fontSize: '28px', fontFamily: 'var(--font-display)', lineHeight: 1 }}
          >
            {value}
          </span>
          {trend && (
            <span
              className="mono font-bold"
              style={{
                color: trend.direction === 'up' ? 'var(--risk-low)' : 'var(--risk-high)',
                fontSize: '14px',
              }}
            >
              {trend.direction === 'up' ? '▲' : '▼'} {trend.value}
            </span>
          )}
        </div>
        {subtext && (
          <span className="mono truncate" style={{ color: 'var(--text-dim)', fontSize: '14px' }}>
            {subtext}
          </span>
        )}
      </div>

      {/* Optional children (sparkline, etc.) */}
      {children && (
        <div className="flex-shrink-0">{children}</div>
      )}

      {/* Decorative corner pulse */}
      <motion.div
        animate={{ opacity: [0.3, 0.6, 0.3] }}
        transition={{ duration: 2, repeat: Infinity }}
        className="w-1.5 h-1.5 rounded-full flex-shrink-0"
        style={{ background: color }}
      />
    </motion.div>
  )
}

interface MiniChartProps {
  data: number[]
  color?: string
  height?: number
  width?: number
}

export function MiniSparkline({ data, color = 'var(--accent)', height = 40, width = 120 }: MiniChartProps) {
  if (data.length < 2) return null

  const max = Math.max(...data)
  const min = Math.min(...data)
  const range = max - min || 1
  const points = data.map((v, i) => {
    const x = (i / (data.length - 1)) * width
    const y = height - ((v - min) / range) * height
    return `${x},${y}`
  }).join(' ')

  return (
    <svg width={width} height={height} className="flex-shrink-0">
      <polyline
        points={points}
        fill="none"
        stroke={color}
        strokeWidth={1.5}
        strokeLinecap="round"
        strokeLinejoin="round"
        opacity={0.7}
      />
      <circle cx={width} cy={height - ((data[data.length - 1] - min) / range) * height} r={2} fill={color} />
    </svg>
  )
}

interface GaugeProps {
  value: number
  max: number
  label: string
  color?: string
  size?: number
}

export function CircularGauge({ value, max, label, color = 'var(--accent)', size = 80 }: GaugeProps) {
  const pct = Math.min(value / max, 1)
  const radius = (size - 8) / 2
  const circumference = 2 * Math.PI * radius
  const dashOffset = circumference * (1 - pct)

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className="flex flex-col items-center gap-2"
    >
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
          {/* Background ring */}
          <circle
            cx={size / 2} cy={size / 2} r={radius}
            fill="none"
            stroke="var(--bg-elevated)"
            strokeWidth={4}
          />
          {/* Value arc */}
          <motion.circle
            cx={size / 2} cy={size / 2} r={radius}
            fill="none"
            stroke={color}
            strokeWidth={4}
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: dashOffset }}
            transition={{ duration: 0.8, ease: 'easeOut' }}
            transform={`rotate(-90 ${size / 2} ${size / 2})`}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="font-bold" style={{ color, fontSize: '18px', fontFamily: 'var(--font-display)' }}>
            {Math.round(pct * 100)}%
          </span>
        </div>
      </div>
      <span className="mono tracking-widest uppercase" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>
        {label}
      </span>
    </motion.div>
  )
}

interface HorizontalBarProps {
  label: string
  value: number
  max: number
  color?: string
  delay?: number
}

export function HorizontalBar({ label, value, max, color = 'var(--accent)', delay = 0 }: HorizontalBarProps) {
  const pct = Math.min(value / max, 1)

  return (
    <motion.div
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay, duration: 0.3 }}
      className="flex flex-col gap-1.5"
    >
      <div className="flex justify-between mono">
        <span style={{ color: 'var(--text-secondary)', fontSize: '15px' }}>{label}</span>
        <span style={{ color }} className="font-bold">{value}</span>
      </div>
      <div className="h-2 rounded-full overflow-hidden" style={{ background: 'var(--bg-elevated)' }}>
        <motion.div
          className="h-full rounded-full"
          style={{ background: color }}
          initial={{ width: 0 }}
          animate={{ width: `${pct * 100}%` }}
          transition={{ delay: delay + 0.1, duration: 0.5, ease: 'easeOut' }}
        />
      </div>
    </motion.div>
  )
}
