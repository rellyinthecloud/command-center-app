import { AnimatePresence, motion } from 'framer-motion'
import { X, Shield, ShieldOff, Eye, Ban } from 'lucide-react'
import { useAppStore } from '../store/useAppStore'
import { useTrustDevice, useIsolateDevice } from '../api/eventBridge'
import { RISK_COLORS } from '../types'
import { clsx } from 'clsx'
import RssiSparkline from '../charts/RssiSparkline'

export default function DeviceDetailDrawer() {
  const { selectedDevice, setSelectedDevice, setView } = useAppStore()
  const { mutate: toggleTrust } = useTrustDevice()
  const { mutate: isolate, isPending: isolating } = useIsolateDevice()

  return (
    <AnimatePresence>
      {selectedDevice && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setSelectedDevice(null)}
            className="absolute inset-0 z-40"
            style={{ background: 'rgba(0,0,0,0.5)' }}
          />

          {/* Drawer */}
          <motion.aside
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'spring', stiffness: 320, damping: 35 }}
            className="absolute right-0 top-0 bottom-0 z-50 flex flex-col w-80 hud-panel"
            style={{ borderLeft: '1px solid var(--border-bright)', borderRight: 'none', boxShadow: 'var(--accent-glow)' }}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-5 py-4 border-b" style={{ borderColor: 'var(--border)' }}>
              <div className="flex items-center gap-2">
                <div
                  className="w-2 h-2 rounded-full"
                  style={{ background: RISK_COLORS[selectedDevice.risk_level] }}
                />
                <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '20px' }}>
                  Device Detail
                </span>
              </div>
              <button onClick={() => setSelectedDevice(null)} style={{ color: 'var(--text-dim)' }}>
                <X size={16} />
              </button>
            </div>

            {/* Body */}
            <div className="flex-1 overflow-y-auto p-5 flex flex-col gap-4">
              {/* Identity */}
              <section className="flex flex-col gap-1">
                <Label>MAC Address</Label>
                <span className="mono font-bold" style={{ color: 'var(--text-primary)' }}>
                  {selectedDevice.mac}
                </span>
                <Label>Name</Label>
                <span className="" style={{ color: 'var(--text-secondary)' }}>
                  {selectedDevice.name || 'Unknown Device'}
                </span>
              </section>

              {/* Stats grid */}
              <div className="grid grid-cols-2 gap-3">
                {[
                  { label: 'Protocol', value: selectedDevice.protocol.toUpperCase() },
                  { label: 'Risk Level', value: selectedDevice.risk_level, color: RISK_COLORS[selectedDevice.risk_level] },
                  { label: 'RSSI', value: `${selectedDevice.rssi} dBm` },
                  { label: 'Status', value: selectedDevice.trusted ? 'TRUSTED' : 'UNKNOWN' },
                ].map(({ label, value, color }) => (
                  <div key={label} className="flex flex-col gap-0.5 p-4 rounded" style={{ background: 'var(--bg-elevated)' }}>
                    <Label>{label}</Label>
                    <span
                      className="mono font-bold"
                      style={{ color: color ?? 'var(--text-primary)' }}
                    >
                      {value}
                    </span>
                  </div>
                ))}
              </div>

              {/* RSSI sparkline */}
              <section className="flex flex-col gap-1">
                <Label>Signal Strength History</Label>
                <div className="rounded overflow-hidden" style={{ background: 'var(--bg-elevated)', height: 60 }}>
                  <RssiSparkline rssi={selectedDevice.rssi} />
                </div>
              </section>

              {/* Tags */}
              {selectedDevice.tags.length > 0 && (
                <section className="flex flex-col gap-1">
                  <Label>Tags</Label>
                  <div className="flex flex-wrap gap-1">
                    {selectedDevice.tags.map((tag) => (
                      <span
                        key={tag}
                        className="mono px-2 py-0.5 rounded"
                        style={{ background: 'var(--accent-muted)', color: 'var(--accent)', border: '1px solid var(--border)' }}
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                </section>
              )}

              {/* Timestamps */}
              <section className="flex flex-col gap-1">
                <Label>First Seen</Label>
                <span className="mono" style={{ color: 'var(--text-secondary)' }}>
                  {new Date(selectedDevice.first_seen).toLocaleString()}
                </span>
                <Label>Last Seen</Label>
                <span className="mono" style={{ color: 'var(--text-secondary)' }}>
                  {new Date(selectedDevice.last_seen).toLocaleString()}
                </span>
              </section>
            </div>

            {/* Actions */}
            <div className="border-t p-5 flex flex-col gap-2" style={{ borderColor: 'var(--border)' }}>
              <button
                onClick={() => toggleTrust(selectedDevice.mac)}
                className={clsx(
                  'flex items-center justify-center gap-2 py-3 px-5 rounded font-semibold tracking-wider uppercase transition-colors',
                )}
                style={{
                  background: selectedDevice.trusted ? 'var(--accent-muted)' : 'rgba(0,200,83,0.15)',
                  color: 'var(--risk-low)',
                  border: '1px solid var(--risk-low)',
                  fontSize: '17px',
                }}
              >
                {selectedDevice.trusted ? <ShieldOff size={14} /> : <Shield size={14} />}
                {selectedDevice.trusted ? 'Mark Untrusted' : 'Mark Trusted'}
              </button>
              <button
                className="flex items-center justify-center gap-2 py-3 px-5 rounded font-semibold tracking-wider uppercase transition-colors"
                style={{
                  background: 'rgba(244,67,54,0.12)',
                  color: 'var(--risk-high)',
                  border: '1px solid var(--risk-high)',
                  fontSize: '17px',
                }}
                onClick={() => { setView('forensics'); setSelectedDevice(null) }}
              >
                <Eye size={14} />
                Investigate
              </button>
              <button
                disabled={isolating}
                className="flex items-center justify-center gap-2 py-3 px-5 rounded font-semibold tracking-wider uppercase transition-colors disabled:opacity-50"
                style={{
                  background: 'rgba(255,23,68,0.08)',
                  color: 'var(--risk-critical)',
                  border: '1px solid rgba(255,23,68,0.3)',
                  fontSize: '17px',
                }}
                onClick={() => isolate(selectedDevice.mac)}
              >
                <Ban size={14} />
                {isolating ? 'Isolating...' : 'Isolate'}
              </button>
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  )
}

function Label({ children }: { children: React.ReactNode }) {
  return (
    <span className="mono tracking-widest uppercase" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>
      {children}
    </span>
  )
}
