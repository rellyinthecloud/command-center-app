import { motion } from 'framer-motion'

export default function ScanPulse() {
  return (
    <motion.div animate={{ opacity: [1, 0.3, 1] }} transition={{ duration: 1.2, repeat: Infinity }}
      className="rounded-full flex-shrink-0" style={{ width: '6px', height: '6px', background: 'var(--risk-medium)' }} />
  )
}
