import { motion } from 'framer-motion'
import type { LucideIcon } from 'lucide-react'

interface EmptyStateProps {
  icon: LucideIcon
  title: string
  subtitle: string
  action?: {
    label: string
    onClick: () => void
  }
}

export default function EmptyState({ icon: Icon, title, subtitle, action }: EmptyStateProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="flex flex-col items-center justify-center gap-4 px-5 py-12 text-center"
    >
      <motion.div
        animate={{ scale: [1, 1.05, 1] }}
        transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }}
      >
        <Icon size={48} style={{ color: 'var(--accent)', opacity: 0.2 }} />
      </motion.div>
      <span className="mono font-bold tracking-widest uppercase" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>
        {title}
      </span>
      <span style={{ color: 'var(--text-dim)', fontSize: '15px', opacity: 0.7, maxWidth: 280 }}>
        {subtitle}
      </span>
      {action && (
        <motion.button
          whileHover={{ scale: 1.04 }}
          whileTap={{ scale: 0.97 }}
          onClick={action.onClick}
          className="flex items-center gap-2 px-5 py-2.5 rounded font-semibold tracking-wide"
          style={{
            background: 'var(--accent-muted)',
            color: 'var(--accent)',
            border: '1px solid var(--border-bright)',
            fontSize: '15px',
          }}
        >
          {action.label}
        </motion.button>
      )}
    </motion.div>
  )
}
