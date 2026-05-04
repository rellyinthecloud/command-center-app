import { motion } from 'framer-motion'
import type { ThreatEvent } from '../../types'
import ThreatRow from './ThreatRow'
import EmptyThreatState from './EmptyThreatState'

export default function ThreatList({ threats }: { threats: ThreatEvent[] }) {
  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex flex-col">
      {threats.length === 0 ? <EmptyThreatState /> : threats.map((t, i) => <ThreatRow key={t.id} threat={t} index={i} />)}
    </motion.div>
  )
}
