import { useEffect, useState, useRef } from 'react'
import { motion } from 'framer-motion'

interface DigitalCounterProps {
  value: number
  label: string
  prefix?: string
  suffix?: string
  decimals?: number
  color?: string
  size?: 'sm' | 'md' | 'lg'
  animate?: boolean
}

export default function DigitalCounter({
  value,
  label,
  prefix = '',
  suffix = '',
  decimals = 0,
  color = 'var(--accent)',
  size = 'md',
  animate = true,
}: DigitalCounterProps) {
  const [displayValue, setDisplayValue] = useState(0)
  const prevValue = useRef(0)

  useEffect(() => {
    if (!animate) {
      setDisplayValue(value)
      return
    }

    const start = prevValue.current
    const end = value
    const duration = 800
    const startTime = performance.now()

    const tick = (now: number) => {
      const elapsed = now - startTime
      const progress = Math.min(elapsed / duration, 1)
      const eased = 1 - Math.pow(1 - progress, 3)
      const current = start + (end - start) * eased
      setDisplayValue(current)

      if (progress < 1) {
        requestAnimationFrame(tick)
      }
    }

    requestAnimationFrame(tick)
    prevValue.current = value
  }, [value, animate])

  const fontSizes = {
    sm: { value: '24px', label: '12px' },
    md: { value: '36px', label: '14px' },
    lg: { value: '52px', label: '16px' },
  }
  const fs = fontSizes[size]

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className="flex flex-col items-center gap-1 px-4 py-3"
    >
      <span className="mono tracking-widest uppercase font-bold" style={{ color: 'var(--text-dim)', fontSize: fs.label }}>
        {label}
      </span>
      <div className="flex items-baseline gap-1">
        {prefix && (
          <span style={{ color, fontSize: fs.value, opacity: 0.7, fontFamily: 'var(--font-display)' }}>
            {prefix}
          </span>
        )}
        <span
          className="font-bold tabular-nums"
          style={{
            color,
            fontSize: fs.value,
            fontFamily: 'var(--font-mono)',
            textShadow: `0 0 ${size === 'lg' ? 20 : 10}px ${color}44`,
            letterSpacing: '-0.02em',
          }}
        >
          {displayValue.toFixed(decimals)}
        </span>
        {suffix && (
          <span style={{ color: 'var(--text-dim)', fontSize: fs.label, fontFamily: 'var(--font-mono)' }}>
            {suffix}
          </span>
        )}
      </div>
    </motion.div>
  )
}
