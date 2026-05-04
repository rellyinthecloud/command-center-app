import { motion } from 'framer-motion'

export default function ProcessingIndicator() {
  return (
    <motion.span animate={{ opacity: [1, 0.4, 1] }} transition={{ duration: 1, repeat: Infinity }}
      className="mono" style={{ color: 'var(--accent)', marginLeft: 4, fontSize: '15px' }}>
      PROCESSING...
    </motion.span>
  )
}
