import { motion } from 'framer-motion'
import { Link2 } from 'lucide-react'

export default function EmptyChain() {
  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex flex-col items-center justify-center h-24 gap-2">
      <Link2 size={20} style={{ color: 'var(--text-dim)', opacity: 0.3 }} />
      <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>Use "Chain" in the tool form to add steps</span>
    </motion.div>
  )
}
