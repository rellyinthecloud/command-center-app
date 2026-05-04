import { motion } from 'framer-motion'
import {
  Shield,
  Wifi,
  Bluetooth,
  Activity,
  AlertTriangle,
  Radio,
  HardDrive,
} from 'lucide-react'
import { useDevices, useThreats, useAgents } from '../api/eventBridge'
import { RISK_COLORS } from '../types'
import StatCard, { MiniSparkline } from './StatCard'

export default function DashboardHeader() {
  const { data: devices = [] } = useDevices()
  const { data: threats = [] } = useThreats(40)
  const { data: agents = [] } = useAgents()

  const wifiCount = devices.filter((d) => d.protocol === 'wifi').length
  const bleCount = devices.filter((d) => d.protocol === 'ble').length
  const critThreats = threats.filter((t) => t.severity === 'CRITICAL').length
  const highThreats = threats.filter((t) => t.severity === 'HIGH').length
  const healthyAgents = agents.filter((a) => a.status === 'healthy').length

  // Fake sparkline data for visual effect
  const deviceTrend = [12, 15, 14, 18, 22, 20, 25, devices.length || 0]
  const threatTrend = [2, 3, 1, 4, 2, 5, 3, threats.length || 0]

  return (
    <div className="grid grid-cols-4 gap-3 flex-shrink-0">
      <StatCard
        icon={HardDrive}
        label="DEVICES DETECTED"
        value={devices.length}
        subtext={`${wifiCount} WiFi · ${bleCount} BLE`}
        color="var(--accent)"
        trend={{ direction: 'up', value: '+12%' }}
        delay={0}
      >
        <MiniSparkline data={deviceTrend} color="var(--accent)" />
      </StatCard>

      <StatCard
        icon={AlertTriangle}
        label="ACTIVE THREATS"
        value={critThreats + highThreats}
        subtext={critThreats > 0 ? `${critThreats} CRITICAL` : 'No critical threats'}
        color={critThreats > 0 ? 'var(--risk-critical)' : 'var(--risk-low)'}
        delay={0.05}
      >
        <MiniSparkline data={threatTrend} color={critThreats > 0 ? 'var(--risk-critical)' : 'var(--risk-low)'} />
      </StatCard>

      <StatCard
        icon={Activity}
        label="AGENTS ONLINE"
        value={`${healthyAgents}/${agents.length}`}
        subtext={healthyAgents === agents.length ? 'All systems nominal' : `${agents.length - healthyAgents} offline`}
        color={healthyAgents === agents.length ? 'var(--risk-low)' : 'var(--risk-medium)'}
        delay={0.1}
      />

      <StatCard
        icon={Radio}
        label="NETWORK STATUS"
        value={devices.length > 0 ? 'ACTIVE' : 'STANDBY'}
        subtext={`RSSI range: ${devices.length > 0 ? Math.min(...devices.map((d) => d.rssi)) : 0} to ${devices.length > 0 ? Math.max(...devices.map((d) => d.rssi)) : 0} dBm`}
        color={devices.length > 0 ? 'var(--accent)' : 'var(--text-dim)'}
        delay={0.15}
      />
    </div>
  )
}
