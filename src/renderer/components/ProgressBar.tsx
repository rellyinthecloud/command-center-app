import { motion } from 'framer-motion'

interface ProgressBarProps {
  value: number
  max: number
  label: string
  color?: string
  showPercent?: boolean
  size?: 'sm' | 'md' | 'lg'
  animated?: boolean
}

export default function ProgressBar({
  value,
  max,
  label,
  color = 'var(--accent)',
  showPercent = true,
  size = 'md',
  animated = true,
}: ProgressBarProps) {
  const pct = Math.min((value / max) * 100, 100)
  const height = size === 'sm' ? 4 : size === 'md' ? 8 : 12

  return (
    <div className="flex flex-col gap-1.5 w-full">
      <div className="flex justify-between items-center">
        <span className="mono font-semibold tracking-wider" style={{ color: 'var(--text-secondary)', fontSize: '14px' }}>
          {label}
        </span>
        {showPercent && (
          <span className="mono font-bold" style={{ color, fontSize: '14px' }}>
            {Math.round(pct)}%
          </span>
        )}
      </div>
      <div
        className="w-full rounded-full overflow-hidden relative"
        style={{ height, background: 'var(--bg-elevated)' }}
      >
        <motion.div
          className="h-full rounded-full relative"
          style={{ background: color }}
          initial={animated ? { width: 0 } : { width: `${pct}%` }}
          animate={{ width: `${pct}%` }}
          transition={animated ? { duration: 0.8, ease: 'easeOut' } : { duration: 0 }}
        >
          {/* Shimmer effect */}
          <div
            className="absolute inset-0"
            style={{
              background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent)',
              animation: 'shimmer 2s infinite',
            }}
          />
        </motion.div>
      </div>
    </div>
  )
}

interface SegmentedBarProps {
  segments: { label: string; value: number; color: string }[]
  total?: number
  height?: number
}

export function SegmentedBar({ segments, total, height = 16 }: SegmentedBarProps) {
  const computedTotal = total ?? segments.reduce((s, seg) => s + seg.value, 0)

  return (
    <div className="flex flex-col gap-2 w-full">
      <div className="flex w-full rounded overflow-hidden" style={{ height }}>
        {segments.map((seg, i) => {
          const pct = (seg.value / computedTotal) * 100
          return (
            <motion.div
              key={i}
              initial={{ width: 0 }}
              animate={{ width: `${pct}%` }}
              transition={{ duration: 0.6, delay: i * 0.05, ease: 'easeOut' }}
              className="h-full relative group cursor-pointer"
              style={{ background: seg.color }}
            >
              {/* Tooltip on hover */}
              <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-10"
                style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', fontSize: '12px' }}
              >
                <span className="mono font-bold" style={{ color: seg.color }}>{seg.label}</span>
                <span style={{ color: 'var(--text-dim)' }}> · {seg.value}</span>
              </div>
            </motion.div>
          )
        })}
      </div>
      <div className="flex gap-3 flex-wrap">
        {segments.map((seg) => (
          <div key={seg.label} className="flex items-center gap-1.5">
            <div className="w-2 h-2 rounded-full" style={{ background: seg.color }} />
            <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>
              {seg.label} · {seg.value}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

interface SignalMeterProps {
  rssi: number
  label?: string
  showDbm?: boolean
}

export function SignalMeter({ rssi, label, showDbm = true }: SignalMeterProps) {
  // RSSI ranges: -30 (excellent) to -90 (poor)
  const clamped = Math.max(-90, Math.min(-30, rssi))
  const strength = ((clamped + 90) / 60) * 100 // 0-100
  const bars = 5
  const activeBars = Math.ceil((strength / 100) * bars)

  const getColor = () => {
    if (strength > 80) return 'var(--risk-low)'
    if (strength > 50) return 'var(--accent)'
    if (strength > 20) return 'var(--risk-medium)'
    return 'var(--risk-high)'
  }

  return (
    <div className="flex items-center gap-2">
      {label && (
        <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '13px', minWidth: 60 }}>
          {label}
        </span>
      )}
      <div className="flex items-end gap-0.5 h-5">
        {Array.from({ length: bars }).map((_, i) => (
          <motion.div
            key={i}
            initial={{ scaleY: 0 }}
            animate={{ scaleY: 1 }}
            transition={{ delay: i * 0.05, duration: 0.2 }}
            className="w-1.5 rounded-t"
            style={{
              height: `${((i + 1) / bars) * 100}%`,
              background: i < activeBars ? getColor() : 'var(--bg-elevated)',
              opacity: i < activeBars ? 1 : 0.3,
            }}
          />
        ))}
      </div>
      {showDbm && (
        <span className="mono font-bold" style={{ color: getColor(), fontSize: '13px', minWidth: 45 }}>
          {rssi} dBm
        </span>
      )}
    </div>
  )
}

interface ThreatMeterProps {
  level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'
}

export function ThreatMeter({ level }: ThreatMeterProps) {
  const levels = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'] as const
  const activeIndex = levels.indexOf(level)

  const colors = {
    LOW: 'var(--risk-low)',
    MEDIUM: 'var(--risk-medium)',
    HIGH: 'var(--risk-high)',
    CRITICAL: 'var(--risk-critical)',
  }

  return (
    <div className="flex items-center gap-1.5">
      {levels.map((l, i) => (
        <motion.div
          key={l}
          initial={{ opacity: 0 }}
          animate={{
            opacity: i <= activeIndex ? 1 : 0.15,
            background: i <= activeIndex ? colors[l] : 'var(--bg-elevated)',
          }}
          className="h-2 rounded-full"
          style={{ width: 24 + i * 8 }}
          transition={{ delay: i * 0.08, duration: 0.3 }}
        />
      ))}
      <span className="mono font-bold ml-1" style={{ color: colors[level], fontSize: '13px' }}>
        {level}
      </span>
    </div>
  )
}
