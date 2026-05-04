import { motion } from 'framer-motion'
import { Play, Loader2 } from 'lucide-react'

export default function ExecuteButton({ isPending, disabled, onClick }: { isPending: boolean; disabled: boolean; onClick: () => void }) {
  return (
    <motion.button whileHover={{ scale: isPending ? 1 : 1.02 }} whileTap={{ scale: 0.97 }} onClick={onClick} disabled={disabled}
      className="flex items-center gap-2 px-4 py-2 rounded font-bold tracking-wide transition-colors disabled:opacity-40 flex-1"
      style={{ background: 'var(--accent-muted)', color: 'var(--accent)', border: '1px solid var(--border-bright)', fontSize: '14px' }}>
      {isPending ? <><Loader2 size={13} className="animate-spin" /> Running</> : <><Play size={13} /> Execute</>}
    </motion.button>
  )
}
