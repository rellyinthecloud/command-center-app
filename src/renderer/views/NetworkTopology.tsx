import { motion } from 'framer-motion'
import { Network } from 'lucide-react'
import ForceGraph from '../charts/ForceGraph'
import DeviceDetailDrawer from '../components/DeviceDetailDrawer'
import { useAgents, useDevices } from '../api/eventBridge'
import { useAppStore } from '../store/useAppStore'

export default function NetworkTopology() {
  const { data: agents = [] } = useAgents()
  const { data: devices = [] } = useDevices()
  const { setSelectedDevice } = useAppStore()

  const handleNodeClick = (id: string, type: 'agent' | 'device') => {
    if (type === 'device') {
      const mac = id.replace('device-', '')
      const device = devices.find((d) => d.mac === mac)
      if (device) setSelectedDevice(device)
    }
  }

  return (
    <div className="relative flex flex-col h-full p-5 gap-4">
      {/* View title — lightweight row */}
      <div className="flex items-center gap-3 flex-shrink-0" style={{ borderBottom: '1px solid var(--border)', paddingBottom: '14px' }}>
        <Network size={18} style={{ color: 'var(--accent)' }} />
        <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '22px', fontFamily: 'var(--font-display)' }}>
          Network Topology
        </span>
        <div className="flex-1" />
        <div className="flex items-center gap-5 mono" style={{ fontSize: '17px' }}>
          <span style={{ color: 'var(--text-primary)' }}>
            <span style={{ color: 'var(--accent)', fontWeight: 700 }}>{agents.length}</span> agents
          </span>
          <span style={{ color: 'var(--text-primary)' }}>
            <span style={{ color: 'var(--accent)', fontWeight: 700 }}>{devices.length}</span> devices
          </span>
        </div>
        {/* Legend */}
        <div className="flex items-center gap-4 mono" style={{ fontSize: '17px' }}>
          <span className="flex items-center gap-2" style={{ color: 'var(--text-primary)' }}>
            <span style={{ color: 'var(--accent)', fontSize: '18px' }}>◈</span> Agent
          </span>
          <span className="flex items-center gap-2" style={{ color: 'var(--text-primary)' }}>
            <span style={{ color: 'var(--risk-high)', fontSize: '18px' }}>●</span> High Risk
          </span>
          <span className="flex items-center gap-2" style={{ color: 'var(--text-primary)' }}>
            <span style={{ color: 'var(--risk-low)', fontSize: '18px' }}>●</span> Trusted
          </span>
        </div>
      </div>

      {/* Graph */}
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.1, duration: 0.4 }}
        className="flex-1 hud-panel overflow-hidden"
      >
        {agents.length === 0 && devices.length === 0 ? (
          <div className="flex items-center justify-center h-full mono" style={{ color: 'var(--text-dim)' }}>
            NO DATA — START EVENT BRIDGE
          </div>
        ) : (
          <ForceGraph agents={agents} devices={devices} onNodeClick={handleNodeClick} />
        )}
      </motion.div>

      <DeviceDetailDrawer />
    </div>
  )
}
