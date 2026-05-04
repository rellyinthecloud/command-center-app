import { motion } from 'framer-motion'

export default function ProcessingPulse() {
  return (
    <motion.span animate={{ opacity: [1, 0.4, 1] }} transition={{ duration: 0.9, repeat: Infinity }}
      className="mono" style={{ color: 'var(--risk-medium)', fontSize: '12px' }}>
      ● processing
    </motion.span>
  )
}
