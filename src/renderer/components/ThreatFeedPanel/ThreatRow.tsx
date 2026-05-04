import { motion } from 'framer-motion'
import { useAckThreat } from '../../api/eventBridge'
import type { ThreatEvent } from '../../types'
import ThreatDot from './ThreatDot'
import SeverityPill from './SeverityPill'
import ThreatMeta from './ThreatMeta'
import AckBadge from './AckBadge'
import AckButton from './AckButton'

export default function ThreatRow({ threat, index }: { threat: ThreatEvent; index: number }) {
  const { isPending: acking } = useAckThreat()
  return (
    <motion.div layout initial={{ y: -16, opacity: 0, scale: 0.97 }}
      animate={{ y: 0, opacity: threat.acknowledged ? 0.4 : 1, scale: 1 }}
      transition={{ type: 'spring', stiffness: 400, damping: 30, delay: index === 0 ? 0 : index * 0.03 }}
      className="flex items-start gap-3 px-5 py-4 border-b group"
      style={{ background: index % 2 === 0 ? 'transparent' : 'rgba(255,255,255,0.025)', borderColor: 'var(--border)' }}>
      <ThreatDot severity={threat.severity} acknowledged={threat.acknowledged} />
      <div className="flex flex-col gap-1.5 flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap">
          <SeverityPill severity={threat.severity} acknowledged={threat.acknowledged} />
          <ThreatMeta timestamp={threat.timestamp} agentId={threat.agent_id} />
          {threat.acknowledged && <AckBadge />}
        </div>
        <p className="truncate" style={{ color: 'var(--text-primary)', lineHeight: 1.5 }}>{threat.description}</p>
        {threat.target && (
          <span className="mono truncate" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>→ {threat.target}</span>
        )}
      </div>
      <AckButton threatId={threat.id} acknowledged={threat.acknowledged} acking={acking} />
    </motion.div>
  )
}
