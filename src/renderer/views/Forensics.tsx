import { motion, AnimatePresence } from 'framer-motion'
import {
  Search, Zap, FileText, Clock, Download, FolderOpen, Wifi,
  Play, RefreshCw, FlaskConical, Square, Loader2, AlertTriangle,
} from 'lucide-react'
import { useState, useEffect, useRef } from 'react'
import { useAgents, useRunCommand, useStartAgent, useStopAgent } from '../api/eventBridge'
import { useAppStore } from '../store/useAppStore'

const INTERFACES = ['wlan0', 'wlan1', 'wlp2s0', 'wlp3s0']

// ---------------------------------------------------------------------------
// Offline screen — launch through command center only
// ---------------------------------------------------------------------------

function ForensicsOffline() {
  const { mutate: startAgent, isPending: starting } = useStartAgent()

  return (
    <div className="flex items-center justify-center h-full p-8">
      <motion.div
        initial={{ opacity: 0, scale: 0.9, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ type: 'spring', stiffness: 200, damping: 20 }}
        className="hud-panel flex flex-col items-center gap-6 px-12 py-10 max-w-lg text-center"
      >
        <div className="relative">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 8, repeat: Infinity, ease: 'linear' }}
            className="absolute inset-[-14px] rounded-full border"
            style={{ borderColor: 'rgba(0,255,157,0.2)', borderStyle: 'dashed' }}
          />
          <Search size={44} style={{ color: 'var(--accent)' }} />
        </div>

        <div className="flex flex-col gap-3">
          <h2
            className="font-bold tracking-widest uppercase"
            style={{ color: 'var(--accent)', fontFamily: 'var(--font-display)', fontSize: '26px' }}
          >
            Forensics Agent
          </h2>
          <p style={{ color: 'var(--text-secondary)' }}>
            SecurityForensicsAgent is offline. Launch it directly from the Command Center.
          </p>
          <p className="mono" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>
            Packet capture · Timeline building · IOC correlation · Report export
          </p>
        </div>

        <motion.button
          whileHover={{ scale: starting ? 1 : 1.04 }}
          whileTap={{ scale: starting ? 1 : 0.97 }}
          disabled={starting}
          onClick={() => startAgent('security_forensics')}
          className="flex items-center gap-3 px-8 py-4 rounded font-bold tracking-widest uppercase disabled:opacity-50"
          style={{
            background: 'var(--accent-muted)',
            color: 'var(--accent)',
            border: '1px solid var(--border-bright)',
            fontSize: '18px',
          }}
        >
          {starting ? (
            <><Loader2 size={16} className="animate-spin" /> LAUNCHING...</>
          ) : (
            <><Zap size={16} /> Launch Forensics Agent</>
          )}
        </motion.button>

        <p className="mono" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>
          STATUS: OFFLINE — PORT 18085
        </p>
      </motion.div>
    </div>
  )
}

// ---------------------------------------------------------------------------
// Live view — full forensics controls
// ---------------------------------------------------------------------------

function ForensicsLive({ agentRunning }: { agentRunning: boolean }) {
  const { mutate: run, isPending } = useRunCommand()
  const { mutate: stopAgent, isPending: stopping } = useStopAgent()
  const { mutate: startAgent, isPending: starting } = useStartAgent()
  const { liveOutput, clearLiveOutput } = useAppStore()

  const [iface, setIface] = useState('wlan0')
  const [duration, setDuration] = useState('30')
  const [hours, setHours] = useState('4')
  const [activeOp, setActiveOp] = useState<string | null>(null)
  const outputRef = useRef<HTMLDivElement>(null)

  // Auto-scroll output to bottom
  useEffect(() => {
    outputRef.current?.scrollTo({ top: outputRef.current.scrollHeight, behavior: 'smooth' })
  }, [liveOutput])

  // Clear pending op indicator when output updates
  useEffect(() => {
    if (!isPending && activeOp) setActiveOp(null)
  }, [isPending, activeOp])

  const runOp = (opId: string, prompt: string) => {
    setActiveOp(opId)
    clearLiveOutput()
    run({ agent_id: 'security_forensics', prompt })
  }

  const ops = [
    {
      id: 'capture',
      icon: <Wifi size={15} />,
      label: 'Capture Packets',
      color: 'var(--accent)',
      prompt: () => `capture_packets interface=${iface} duration=${duration}`,
    },
    {
      id: 'timeline',
      icon: <Clock size={15} />,
      label: 'Build Timeline',
      color: 'var(--risk-medium)',
      prompt: () => `build_timeline hours=${hours}`,
    },
    {
      id: 'evidence',
      icon: <FolderOpen size={15} />,
      label: 'List Evidence',
      color: 'var(--text-secondary)',
      prompt: () => 'list_evidence',
    },
    {
      id: 'report',
      icon: <Download size={15} />,
      label: 'Export Report',
      color: 'var(--risk-low)',
      prompt: () => 'export_report format=txt',
    },
  ]

  return (
    <div className="flex h-full gap-4">
      {/* ── Sidebar ── */}
      <div className="flex flex-col gap-3 w-72 flex-shrink-0">

        {/* Agent status + controls */}
        <div className="hud-panel px-5 py-4 flex items-center gap-4">
          <div
            className="w-2.5 h-2.5 rounded-full flex-shrink-0 animate-blink"
            style={{ background: 'var(--risk-low)' }}
          />
          <div className="flex flex-col gap-0.5 flex-1 min-w-0">
            <span style={{ color: 'var(--accent)', fontWeight: 700, letterSpacing: '0.1em', fontSize: '17px' }}>
              FORENSICS ONLINE
            </span>
            <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>
              port 18085 · rnj-1:8b
            </span>
          </div>
          {/* Stop / Restart controls */}
          <div className="flex gap-1 flex-shrink-0">
            <button
              disabled={stopping || starting}
              title="Restart agent"
              onClick={() => {
                stopAgent('security_forensics', {
                  onSuccess: () => startAgent('security_forensics'),
                })
              }}
              className="p-1.5 rounded transition-colors hover:bg-white/10 disabled:opacity-30"
              style={{ color: 'var(--text-dim)' }}
            >
              {(stopping || starting) ? <Loader2 size={13} className="animate-spin" /> : <RefreshCw size={13} />}
            </button>
            <button
              disabled={stopping}
              title="Stop agent"
              onClick={() => stopAgent('security_forensics')}
              className="p-1.5 rounded transition-colors hover:bg-red-900/30 disabled:opacity-30"
              style={{ color: 'var(--risk-high)' }}
            >
              <Square size={13} />
            </button>
          </div>
        </div>

        {/* Capture settings */}
        <div className="hud-panel px-5 py-4 flex flex-col gap-3">
          <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '17px' }}>
            Capture Settings
          </span>

          <div className="flex flex-col gap-1.5">
            <span className="mono" style={{ color: 'var(--text-secondary)', fontSize: '13px' }}>Interface</span>
            <select
              value={iface}
              onChange={(e) => setIface(e.target.value)}
              className="mono px-3 py-2 rounded outline-none border"
              style={{ background: 'var(--bg-elevated)', color: 'var(--text-primary)', borderColor: 'var(--border)', fontSize: '14px' }}
            >
              {INTERFACES.map((i) => <option key={i} value={i}>{i}</option>)}
            </select>
          </div>

          <div className="flex flex-col gap-1.5">
            <span className="mono" style={{ color: 'var(--text-secondary)', fontSize: '13px' }}>Duration (seconds)</span>
            <input
              type="number"
              min={5}
              max={300}
              value={duration}
              onChange={(e) => setDuration(e.target.value)}
              className="mono px-3 py-2 rounded outline-none border bg-transparent"
              style={{ color: 'var(--text-primary)', borderColor: 'var(--border)', fontSize: '14px' }}
            />
          </div>

          <div className="flex flex-col gap-1.5">
            <span className="mono" style={{ color: 'var(--text-secondary)', fontSize: '13px' }}>Timeline window (hours)</span>
            <input
              type="number"
              min={1}
              max={168}
              value={hours}
              onChange={(e) => setHours(e.target.value)}
              className="mono px-3 py-2 rounded outline-none border bg-transparent"
              style={{ color: 'var(--text-primary)', borderColor: 'var(--border)', fontSize: '14px' }}
            />
          </div>
        </div>

        {/* Operation buttons */}
        <div className="flex flex-col gap-2">
          {ops.map((op) => (
            <motion.button
              key={op.id}
              whileHover={{ scale: isPending ? 1 : 1.01, x: isPending ? 0 : 2 }}
              whileTap={{ scale: isPending ? 1 : 0.97 }}
              onClick={() => runOp(op.id, op.prompt())}
              disabled={isPending}
              className="flex items-center gap-3 px-5 py-4 rounded hud-panel text-left transition-colors disabled:opacity-40"
              style={{
                borderColor: activeOp === op.id ? op.color : 'var(--border)',
                boxShadow: activeOp === op.id ? `0 0 14px ${op.color}25` : 'none',
              }}
            >
              <span style={{ color: op.color, flexShrink: 0 }}>{op.icon}</span>
              <span style={{ color: op.color, fontWeight: 600, letterSpacing: '0.05em', fontSize: '15px' }}>
                {op.label}
              </span>
              <div className="ml-auto flex-shrink-0">
                {activeOp === op.id ? (
                  <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}>
                    <RefreshCw size={13} style={{ color: op.color }} />
                  </motion.div>
                ) : (
                  <Play size={11} style={{ color: 'var(--text-dim)' }} />
                )}
              </div>
            </motion.button>
          ))}
        </div>

        {/* Clear output */}
        {liveOutput && (
          <button
            onClick={clearLiveOutput}
            className="mono px-5 py-2.5 rounded border transition-colors hover:bg-white/5 text-left"
            style={{ borderColor: 'var(--border)', color: 'var(--text-dim)', fontSize: '13px' }}
          >
            Clear Output
          </button>
        )}
      </div>

      {/* ── Output panel ── */}
      <div className="flex-1 hud-panel flex flex-col overflow-hidden">
        <div className="flex items-center gap-3 px-5 py-3.5 border-b flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
          <FileText size={15} style={{ color: 'var(--accent)' }} />
          <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '17px' }}>
            Forensic Output
          </span>
          {isPending && (
            <motion.span
              animate={{ opacity: [1, 0.4, 1] }}
              transition={{ duration: 0.9, repeat: Infinity }}
              className="mono"
              style={{ color: 'var(--accent)', fontSize: '14px' }}
            >
              PROCESSING...
            </motion.span>
          )}
        </div>

        <div
          ref={outputRef}
          className="flex-1 overflow-y-auto px-5 py-4 mono"
          style={{ color: 'var(--accent)', lineHeight: 1.7, background: 'var(--bg-base)', fontSize: '14px' }}
        >
          {liveOutput ? (
            <pre className="whitespace-pre-wrap break-words">{liveOutput}</pre>
          ) : (
            <span style={{ color: 'var(--text-dim)', fontSize: '14px' }}>
              Select an operation to begin forensic analysis...
            </span>
          )}
        </div>
      </div>
    </div>
  )
}

// ---------------------------------------------------------------------------
// Root view
// ---------------------------------------------------------------------------

export default function Forensics() {
  const { data: agents = [] } = useAgents()
  const agent = agents.find((a) => a.agent_id === 'security_forensics')
  const isOnline = agent?.status === 'healthy'
  const isRunning = agent?.running ?? false

  return (
    <div className="flex flex-col h-full p-5 gap-4">
      {/* Header */}
      <div
        className="flex items-center gap-3 flex-shrink-0"
        style={{ borderBottom: '1px solid var(--border)', paddingBottom: '14px' }}
      >
        <FlaskConical size={18} style={{ color: isOnline ? 'var(--risk-low)' : 'var(--text-dim)' }} />
        <span
          className="font-bold tracking-widest uppercase"
          style={{ color: 'var(--accent)', fontSize: '22px', fontFamily: 'var(--font-display)' }}
        >
          Network Forensics
        </span>
        <div className="flex-1" />

        {/* Running indicator */}
        {isRunning && !isOnline && (
          <span
            className="mono font-bold px-3 py-1 rounded flex items-center gap-2"
            style={{ fontSize: '13px', color: 'var(--risk-medium)', background: 'rgba(255,152,0,0.1)', border: '1px solid var(--risk-medium)' }}
          >
            <Loader2 size={12} className="animate-spin" /> STARTING...
          </span>
        )}

        <span
          className="mono font-bold px-3 py-1 rounded"
          style={{
            fontSize: '13px',
            color: isOnline ? 'var(--risk-low)' : 'var(--text-dim)',
            background: isOnline ? 'rgba(76,175,80,0.1)' : 'var(--bg-elevated)',
            border: `1px solid ${isOnline ? 'var(--risk-low)' : 'var(--border)'}`,
          }}
        >
          {isOnline ? '● AGENT ONLINE' : '○ AGENT OFFLINE'}
        </span>
      </div>

      {/* Content */}
      <div className="flex-1 min-h-0">
        <AnimatePresence mode="wait">
          {isOnline ? (
            <motion.div key="live" className="h-full" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
              <ForensicsLive agentRunning={isRunning} />
            </motion.div>
          ) : (
            <motion.div key="offline" className="h-full" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
              <ForensicsOffline />
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}
