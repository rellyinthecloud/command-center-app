import { motion, AnimatePresence } from 'framer-motion'
import { useState } from 'react'
import { useDevices } from '../../api/eventBridge'
import { useAppStore } from '../../store/useAppStore'
import { exportDevices } from '../../utils/export'
import type { Protocol } from '../../types'
import { RISK_RANK } from './constants'
import DeviceHeader from './DeviceHeader'
import ProtocolTabs from './ProtocolTabs'
import DeviceSearch from './DeviceSearch'
import DeviceList from './DeviceList'

export default function DeviceInventoryPanel() {
  const { setSelectedDevice } = useAppStore()
  const [filter, setFilter] = useState<Protocol | 'all'>('all')
  const [search, setSearch] = useState('')
  const { data: devices = [] } = useDevices(filter === 'all' ? undefined : filter)

  const q = search.trim().toLowerCase()
  const sorted = [...devices]
    .filter((d) => !q || d.name.toLowerCase().includes(q) || d.mac.toLowerCase().includes(q) || d.risk_level.toLowerCase().includes(q))
    .sort((a, b) => {
      if (a.trusted !== b.trusted) return a.trusted ? 1 : -1
      return RISK_RANK[b.risk_level] - RISK_RANK[a.risk_level]
    })

  return (
    <div className="hud-panel flex flex-col h-full overflow-hidden">
      <DeviceHeader count={devices.length} onExport={() => exportDevices(devices, 'csv')} />
      <ProtocolTabs active={filter} onChange={setFilter} />
      <DeviceSearch value={search} onChange={setSearch} onClear={() => setSearch('')} />
      <div className="flex-1 overflow-y-auto">
        <AnimatePresence initial={false}>
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex flex-col">
            <DeviceList devices={sorted} onSelect={setSelectedDevice} />
          </motion.div>
        </AnimatePresence>
      </div>
    </div>
  )
}
