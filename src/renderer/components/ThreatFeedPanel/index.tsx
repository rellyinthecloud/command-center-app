import { AnimatePresence } from 'framer-motion'
import { useState } from 'react'
import { useThreats, useClearThreats } from '../../api/eventBridge'
import { exportThreats } from '../../utils/export'
import type { Severity } from '../../types'
import ThreatHeader from './ThreatHeader'
import FilterBar from './FilterBar'
import ThreatList from './ThreatList'

export default function ThreatFeedPanel() {
  const [sevFilter, setSevFilter] = useState<Severity | 'ALL'>('ALL')
  const [showAcked, setShowAcked] = useState(false)
  const { mutate: clearThreats, isPending: clearing } = useClearThreats()
  const { data: threats = [] } = useThreats(80, sevFilter === 'ALL' ? undefined : sevFilter, showAcked)

  const critCount = threats.filter((t) => t.severity === 'CRITICAL' && !t.acknowledged).length
  const highCount = threats.filter((t) => t.severity === 'HIGH' && !t.acknowledged).length
  const ackedCount = threats.filter((t) => t.acknowledged).length

  return (
    <div className="hud-panel flex flex-col h-full overflow-hidden">
      <ThreatHeader critCount={critCount} highCount={highCount} onExport={() => exportThreats(threats)} />
      <FilterBar sevFilter={sevFilter} showAcked={showAcked} ackedCount={ackedCount} clearing={clearing}
        onSevChange={setSevFilter} onAckedToggle={() => setShowAcked(!showAcked)} onClearAcked={() => clearThreats(true)} />
      <div className="flex-1 overflow-y-auto">
        <AnimatePresence initial={false}>
          <ThreatList threats={threats} />
        </AnimatePresence>
      </div>
    </div>
  )
}
