import { motion } from 'framer-motion'
import { RefreshCw } from 'lucide-react'
import type { ScanRecord } from '../../types'

export default function ActiveScanBadge({ scan }: { scan: ScanRecord }) {
  return (
    <span className="flex items-center gap-1.5 mono px-2 py-1 rounded"
      style={{ background: 'var(--bg-elevated)', color: 'var(--risk-medium)', border: '1px solid rgba(255,167,38,0.3)', fontSize: '11px' }}>
      <motion.div animate={{ rotate: 360 }} transition={{ duration: 1.5, repeat: Infinity, ease: 'linear' }}>
        <RefreshCw size={10} />
      </motion.div>
      <span className="uppercase" style={{ letterSpacing: '0.06em' }}>{scan.type}</span>
      <span style={{ color: 'var(--text-dim)' }}>·</span>
      <span style={{ color: 'var(--text-dim)' }}>{scan.interface}</span>
    </span>
  )
}
