import { motion } from 'framer-motion'
import { Play, Loader2 } from 'lucide-react'

export default function ExecuteChainButton({ isPending, disabled, onClick }: { isPending: boolean; disabled: boolean; onClick: () => void }) {
  return (
    <motion.button whileHover={{ scale: isPending ? 1 : 1.02 }} whileTap={{ scale: 0.97 }} onClick={onClick} disabled={disabled}
      className="flex items-center gap-1.5 px-3 py-1.5 rounded font-bold transition-colors disabled:opacity-40 flex-shrink-0"
      style={{ background: 'var(--accent-muted)', color: 'var(--accent)', border: '1px solid var(--border-bright)', fontSize: '12px' }}>
      {isPending ? <Loader2 size={11} className="animate-spin" /> : <Play size={11} />}
      {isPending ? 'Running…' : 'Execute Chain'}
    </motion.button>
  )
}
