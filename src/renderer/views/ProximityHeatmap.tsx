import { motion, AnimatePresence } from 'framer-motion'
import { Radio, AlertTriangle, Wifi, Bluetooth, ScanLine, RefreshCw, ChevronRight, Terminal } from 'lucide-react'
import RssiHeatmap from '../charts/RssiHeatmap'
import DeviceDetailDrawer from '../components/DeviceDetailDrawer'
import { useDevices, useRunCommand } from '../api/eventBridge'
import { useAppStore } from '../store/useAppStore'
import { RISK_COLORS } from '../types'
import { useState } from 'react'

const SCAN_ACTIONS = [
  { id: 'scan-wifi',  label: 'Scan WiFi',  icon: <Wifi size={14} />,       prompt: 'scan_wifi',  color: 'var(--accent)' },
  { id: 'scan-ble',   label: 'Scan BLE',   icon: <Bluetooth size={14} />,  prompt: 'scan_ble',   color: '#7c6fef' },
  { id: 'scan-all',   label: 'Scan All',   icon: <ScanLine size={14} />,   prompt: 'scan_all',   color: 'var(--risk-medium)' },
]

export default function ProximityHeatmap() {
  const { data: devices = [] } = useDevices()
  const { setSelectedDevice, liveOutput, clearLiveOutput } = useAppStore()
  const { mutate: run, isPending } = useRunCommand()
  const [activeAction, setActiveAction] = useState<string | null>(null)

  const critCount = devices.filter((d) => d.risk_level === 'CRITICAL' || d.risk_level === 'HIGH').length

  const handleScan = (actionId: string, prompt: string) => {
    setActiveAction(actionId)
    clearLiveOutput()
    run(
      { agent_id: 'wireless_discovery', prompt },
      { onSettled: () => setActiveAction(null) },
    )
  }

  return (
    <div className="relative flex flex-col h-full p-5 gap-4">
      {/* View title */}
      <div
        className="flex items-center gap-3 flex-shrink-0"
        style={{ borderBottom: '1px solid var(--border)', paddingBottom: '14px' }}
      >
        <Radio size={18} style={{ color: critCount > 0 ? 'var(--risk-high)' : 'var(--accent)' }} />
        <span
          className="font-bold tracking-widest uppercase"
          style={{ color: 'var(--accent)', fontSize: '22px', fontFamily: 'var(--font-display)' }}
        >
          Proximity Heatmap
        </span>
        <div className="flex-1" />

        {/* Scan action buttons */}
        <div className="flex items-center gap-2">
          {SCAN_ACTIONS.map((action) => (
            <motion.button
              key={action.id}
              whileHover={{ scale: 1.04 }}
              whileTap={{ scale: 0.96 }}
              onClick={() => handleScan(action.id, action.prompt)}
              disabled={isPending}
              className="flex items-center gap-2 px-4 py-2 rounded font-semibold tracking-wide disabled:opacity-40 transition-colors"
              style={{
                background: activeAction === action.id ? `${action.color}22` : 'var(--bg-elevated)',
                color: action.color,
                border: `1px solid ${activeAction === action.id ? action.color : 'var(--border)'}`,
                fontSize: '15px',
              }}
            >
              {activeAction === action.id ? (
                <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}>
                  <RefreshCw size={13} />
                </motion.div>
              ) : (
                action.icon
              )}
              {action.label}
            </motion.button>
          ))}
        </div>

        {critCount > 0 && (
          <span
            className="flex items-center gap-2 mono font-bold px-4 py-2 rounded"
            style={{
              background: 'rgba(244,67,54,0.12)',
              color: 'var(--risk-high)',
              border: '1px solid var(--risk-high)',
              fontSize: '15px',
            }}
          >
            <AlertTriangle size={14} />
            {critCount} HIGH+
          </span>
        )}
      </div>

      {/* Scan output mini panel */}
      <AnimatePresence>
        {liveOutput && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="hud-panel flex-shrink-0 overflow-hidden"
            style={{ maxHeight: '120px' }}
          >
            <div className="flex items-center gap-2 px-4 py-2 border-b" style={{ borderColor: 'var(--border)' }}>
              <Terminal size={12} style={{ color: 'var(--accent)' }} />
              <span className="mono font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '13px' }}>
                Scan Output
              </span>
              {isPending && (
                <motion.span
                  animate={{ opacity: [1, 0.4, 1] }}
                  transition={{ duration: 0.9, repeat: Infinity }}
                  className="mono"
                  style={{ color: 'var(--accent)', fontSize: '13px' }}
                >
                  SCANNING...
                </motion.span>
              )}
              <button
                onClick={clearLiveOutput}
                className="ml-auto mono text-xs hover:text-white/60 transition-colors"
                style={{ color: 'var(--text-dim)', fontSize: '12px' }}
              >
                clear
              </button>
            </div>
            <div className="px-4 py-2 overflow-y-auto mono" style={{ color: 'var(--accent)', fontSize: '13px', maxHeight: '80px', background: 'var(--bg-base)' }}>
              <pre className="whitespace-pre-wrap break-words">{liveOutput.slice(-800)}</pre>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Main layout: heatmap + sidebar */}
      <div className="flex gap-4 flex-1 min-h-0">
        {/* Heatmap panel */}
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.1, duration: 0.5 }}
          className="flex-1 hud-panel relative"
          style={{ padding: '20px' }}
        >
          {/* Concentric rings overlay — positioned inside the panel padding */}
          <svg
            className="absolute pointer-events-none"
            style={{ top: '20px', left: '20px', right: '20px', bottom: '20px', width: 'calc(100% - 40px)', height: 'calc(100% - 40px)' }}
          >
            {[0.15, 0.32, 0.48, 0.65].map((r, i) => (
              <ellipse
                key={i}
                cx="50%" cy="50%"
                rx={`${r * 100}%`} ry={`${r * 100}%`}
                fill="none"
                stroke="rgba(0,255,157,0.07)"
                strokeWidth={1}
                strokeDasharray="6 6"
              />
            ))}
            {[
              { r: 0.15, label: 'close' },
              { r: 0.32, label: '~5m' },
              { r: 0.48, label: '~15m' },
              { r: 0.65, label: '~30m' },
            ].map(({ r, label }) => (
              <text
                key={label}
                x={`${50 + r * 50}%`}
                y="50%"
                dy={-8}
                style={{ fontSize: '13px', fontFamily: 'var(--font-mono)', fill: 'rgba(0,255,157,0.35)' }}
              >
                {label}
              </text>
            ))}
          </svg>

          {devices.length === 0 ? (
            <div
              className="flex flex-col items-center justify-center h-full gap-4"
              style={{ color: 'var(--text-dim)' }}
            >
              <Radio size={40} style={{ opacity: 0.2 }} />
              <span className="mono" style={{ fontSize: '15px' }}>NO DEVICES DETECTED</span>
              <span style={{ fontSize: '15px', color: 'var(--text-dim)' }}>
                Run a scan using the buttons above
              </span>
            </div>
          ) : (
            <RssiHeatmap devices={devices} onDeviceClick={(mac) => {
              const d = devices.find((dev) => dev.mac === mac)
              if (d) setSelectedDevice(d)
            }} />
          )}
        </motion.div>

        {/* Device list sidebar */}
        <div
          className="flex-shrink-0 hud-panel flex flex-col overflow-hidden"
          style={{ width: '260px' }}
        >
          <div
            className="px-5 py-4 border-b font-bold tracking-widest uppercase flex-shrink-0 flex items-center justify-between"
            style={{ color: 'var(--accent)', borderColor: 'var(--border)', fontSize: '20px' }}
          >
            <span>Devices</span>
            <span
              className="mono font-semibold"
              style={{ background: 'var(--accent-muted)', color: 'var(--accent)', fontSize: '15px', padding: '2px 8px', borderRadius: 4 }}
            >
              {devices.length}
            </span>
          </div>
          <div className="flex-1 overflow-y-auto">
            {devices.length === 0 ? (
              <div className="px-5 py-6 mono text-center" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>
                —
              </div>
            ) : (
              [...devices]
                .sort((a, b) => b.rssi - a.rssi)
                .map((d, i) => (
                  <motion.button
                    key={d.mac}
                    initial={{ x: 10, opacity: 0 }}
                    animate={{ x: 0, opacity: 1 }}
                    transition={{ delay: i * 0.04 }}
                    whileHover={{ backgroundColor: 'rgba(255,255,255,0.04)' }}
                    onClick={() => setSelectedDevice(d)}
                    className="flex items-center gap-4 px-5 py-4 border-b w-full text-left transition-colors"
                    style={{ borderColor: 'var(--border)' }}
                  >
                    <div
                      className="w-2.5 h-2.5 rounded-full flex-shrink-0"
                      style={{ background: RISK_COLORS[d.risk_level] }}
                    />
                    <div className="flex flex-col flex-1 min-w-0 gap-0.5">
                      {/* Device name — inherits body */}
                      <span className="truncate font-medium" style={{ color: 'var(--text-primary)' }}>
                        {d.name || 'Unknown'}
                      </span>
                      <span className="mono truncate" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>
                        {d.rssi} dBm
                      </span>
                    </div>
                    <ChevronRight size={13} style={{ color: 'var(--text-dim)', flexShrink: 0 }} />
                  </motion.button>
                ))
            )}
          </div>
        </div>
      </div>

      <DeviceDetailDrawer />
    </div>
  )
}
