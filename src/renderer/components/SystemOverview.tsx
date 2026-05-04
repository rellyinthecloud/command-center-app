import { motion } from 'framer-motion'
import { Shield, Radio, Zap, AlertTriangle, Activity, Wifi } from 'lucide-react'
import { useDevices, useThreats, useAgents, useSystemStatus } from '../api/eventBridge'
import DigitalCounter from './DigitalCounter'
import LedIndicator from './LedIndicator'
import { SignalMeter, ThreatMeter } from './ProgressBar'
import { CircularGauge } from './StatCard'
import { RISK_COLORS } from '../types'

export default function SystemOverview() {
  const { data: devices = [] } = useDevices()
  const { data: threats = [] } = useThreats(40)
  const { data: agents = [] } = useAgents()
  const { data: status } = useSystemStatus()

  const wifiCount = devices.filter((d) => d.protocol === 'wifi').length
  const bleCount = devices.filter((d) => d.protocol === 'ble').length
  const trustedCount = devices.filter((d) => d.trusted).length
  const critThreats = threats.filter((t) => t.severity === 'CRITICAL').length
  const highThreats = threats.filter((t) => t.severity === 'HIGH').length
  const healthyAgents = agents.filter((a) => a.status === 'healthy').length

  const systemHealth = agents.length > 0 ? (healthyAgents / agents.length) * 100 : 0
  const securityScore = Math.max(0, 100 - critThreats * 15 - highThreats * 5)

  return (
    <div className="flex flex-col gap-4 p-5">
      {/* Top status bar */}
      <div className="flex items-center gap-6 hud-panel px-5 py-3">
        <LedIndicator status={systemHealth > 80 ? 'online' : systemHealth > 50 ? 'warning' : 'critical'} label="SYSTEM" />
        <div className="w-px h-6" style={{ background: 'var(--border)' }} />
        <LedIndicator status={critThreats > 0 ? 'critical' : highThreats > 0 ? 'warning' : 'online'} label="SECURITY" />
        <div className="w-px h-6" style={{ background: 'var(--border)' }} />
        <LedIndicator status={devices.length > 0 ? 'online' : 'standby'} label="NETWORK" />
        <div className="flex-1" />
        <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '14px' }}>
          {new Date().toLocaleTimeString('en-US', { hour12: false })}
        </span>
      </div>

      {/* Gauges row */}
      <div className="grid grid-cols-3 gap-4">
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0 }}
          className="hud-panel flex flex-col items-center p-5"
        >
          <CircularGauge value={systemHealth} max={100} label="SYSTEM HEALTH" color="var(--accent)" size={100} />
          <div className="mt-3 grid grid-cols-2 gap-x-6 gap-y-1">
            <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>AGENTS</span>
            <span className="mono font-bold" style={{ color: 'var(--accent)', fontSize: '13px' }}>{healthyAgents}/{agents.length}</span>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.05 }}
          className="hud-panel flex flex-col items-center p-5"
        >
          <CircularGauge value={securityScore} max={100} label="SECURITY SCORE" color={securityScore > 80 ? 'var(--risk-low)' : securityScore > 50 ? 'var(--risk-medium)' : 'var(--risk-high)'} size={100} />
          <div className="mt-3 grid grid-cols-2 gap-x-6 gap-y-1">
            <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>THREATS</span>
            <span className="mono font-bold" style={{ color: critThreats > 0 ? 'var(--risk-critical)' : 'var(--accent)', fontSize: '13px' }}>{critThreats} CRIT</span>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="hud-panel flex flex-col items-center p-5"
        >
          <CircularGauge value={devices.length > 0 ? 100 : 0} max={100} label="NETWORK ACTIVITY" color={devices.length > 0 ? 'var(--accent)' : 'var(--text-dim)'} size={100} />
          <div className="mt-3 grid grid-cols-2 gap-x-6 gap-y-1">
            <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>DEVICES</span>
            <span className="mono font-bold" style={{ color: 'var(--accent)', fontSize: '13px' }}>{devices.length}</span>
          </div>
        </motion.div>
      </div>

      {/* Digital counters row */}
      <div className="grid grid-cols-5 gap-3">
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.15 }} className="hud-panel">
          <DigitalCounter value={devices.length} label="DEVICES" color="var(--accent)" />
        </motion.div>
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.2 }} className="hud-panel">
          <DigitalCounter value={threats.length} label="THREATS" color={critThreats > 0 ? 'var(--risk-critical)' : 'var(--accent)'} />
        </motion.div>
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.25 }} className="hud-panel">
          <DigitalCounter value={healthyAgents} label="AGENTS" color="var(--risk-low)" />
        </motion.div>
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.3 }} className="hud-panel">
          <DigitalCounter value={wifiCount} label="WIFI" color="#7aa2f7" />
        </motion.div>
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.35 }} className="hud-panel">
          <DigitalCounter value={bleCount} label="BLE" color="#bb9af7" />
        </motion.div>
      </div>

      {/* Signal meters for top devices */}
      {devices.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="hud-panel p-5"
        >
          <div className="flex items-center gap-2 mb-4">
            <Wifi size={16} style={{ color: 'var(--accent)' }} />
            <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '18px' }}>
              Signal Strength
            </span>
          </div>
          <div className="grid grid-cols-2 gap-3">
            {devices.slice(0, 6).map((device) => (
              <SignalMeter
                key={device.mac}
                rssi={device.rssi}
                label={device.name || device.mac.slice(0, 12)}
              />
            ))}
          </div>
        </motion.div>
      )}

      {/* Threat meter */}
      {threats.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.45 }}
          className="hud-panel p-5"
        >
          <div className="flex items-center gap-2 mb-4">
            <AlertTriangle size={16} style={{ color: 'var(--risk-critical)' }} />
            <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--risk-critical)', fontSize: '18px' }}>
              Threat Level
            </span>
          </div>
          <ThreatMeter level={critThreats > 0 ? 'CRITICAL' : highThreats > 0 ? 'HIGH' : threats.length > 0 ? 'MEDIUM' : 'LOW'} />
        </motion.div>
      )}
    </div>
  )
}
