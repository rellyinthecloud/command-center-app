import { motion } from 'framer-motion'

export default function ScanActiveIndicator({ count }: { count: number }) {
  return (
    <div className="flex items-center gap-1.5">
      <motion.div animate={{ opacity: [1, 0.2, 1] }} transition={{ duration: 1.0, repeat: Infinity }}
        className="rounded-full flex-shrink-0" style={{ width: '6px', height: '6px', background: 'var(--risk-medium)' }} />
      <span className="mono font-bold" style={{ color: 'var(--risk-medium)', fontSize: '11px', letterSpacing: '0.08em' }}>
        SCAN ×{count}
      </span>
    </div>
  )
}
