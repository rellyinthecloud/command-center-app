import { motion } from 'framer-motion'
import { Play, RefreshCw } from 'lucide-react'

export default function StartScanButton({ isPending, color, disabled, onClick }: { isPending: boolean; color: string; disabled: boolean; onClick: () => void }) {
  return (
    <motion.button whileHover={{ scale: isPending ? 1 : 1.02 }} whileTap={{ scale: isPending ? 1 : 0.97 }}
      type="button" disabled={disabled} onClick={onClick}
      className="flex items-center gap-2 px-4 py-1.5 rounded font-bold tracking-wide transition-colors disabled:opacity-40"
      style={{ background: `${color}22`, color, border: `1px solid ${color}`, fontSize: '14px' }}>
      {isPending ? <><RefreshCw size={13} className="animate-spin" /> SCANNING</> : <><Play size={13} /> Start Scan</>}
    </motion.button>
  )
}
