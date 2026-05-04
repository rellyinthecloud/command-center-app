import { motion, AnimatePresence } from 'framer-motion'
import { Activity, Wifi, WifiOff, ChevronDown, Play, Square, Loader2 } from 'lucide-react'
import { useAgents, useSystemStatus, useStartAgent, useStopAgent } from '../api/eventBridge'
import { useAppStore } from '../store/useAppStore'
import type { AgentInfo } from '../types'
import { clsx } from 'clsx'

const MODEL_ABBREV: Record<string, string> = {
  'rnj-1:8b':            'RNJ-1 8B',
  'nemotron-3-nano:4b':  'NEMO 4B',
  'gemma3:8b':           'GEMMA 8B',
}

function AgentRow({ agent, index }: { agent: AgentInfo; index: number }) {
  const { mutate: start, isPending: starting } = useStartAgent()
  const { mutate: stop, isPending: stopping } = useStopAgent()
  const healthy = agent.status === 'healthy'
  const busy = starting || stopping

  return (
    <motion.div
      key={agent.agent_id}
      initial={{ x: -10, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ delay: index * 0.04 }}
      className="flex items-center gap-3 px-4 py-3 rounded"
      style={{ background: 'var(--bg-elevated)' }}
    >
      {/* Health indicator */}
      <div className="relative flex-shrink-0">
        {healthy ? (
          <Wifi size={13} style={{ color: 'var(--accent)' }} />
        ) : (
          <WifiOff size={13} style={{ color: 'var(--risk-high)' }} />
        )}
        {healthy && (
          <div
            className="absolute inset-[-3px] rounded-full animate-pulse-ring"
            style={{ border: '1px solid var(--accent)', opacity: 0.3 }}
          />
        )}
      </div>

      {/* Name + model */}
      <div className="flex flex-col flex-1 min-w-0 gap-0.5">
        <span className="font-semibold truncate" style={{ color: 'var(--text-primary)', fontSize: '15px' }}>
          {agent.name}
        </span>
        <span className="mono truncate" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>
          {MODEL_ABBREV[agent.model] ?? agent.model} · :{agent.port}
        </span>
      </div>

      {/* Status badge */}
      <span
        className={clsx('px-2 py-0.5 rounded mono font-bold flex-shrink-0', healthy ? 'badge-low' : 'badge-high')}
        style={{ border: '1px solid', fontSize: '13px' }}
      >
        {healthy ? 'OK' : 'ERR'}
      </span>

      {/* Start / Stop button */}
      {busy ? (
        <div className="flex-shrink-0 p-1">
          <Loader2 size={14} className="animate-spin" style={{ color: 'var(--accent)' }} />
        </div>
      ) : agent.running ? (
        <button
          onClick={() => stop(agent.agent_id)}
          title="Stop agent"
          className="flex-shrink-0 p-1 rounded transition-colors hover:bg-red-900/30"
          style={{ color: 'var(--risk-high)' }}
        >
          <Square size={13} />
        </button>
      ) : (
        <button
          onClick={() => start(agent.agent_id)}
          title="Start agent"
          className="flex-shrink-0 p-1 rounded transition-colors hover:bg-white/10"
          style={{ color: 'var(--risk-low)' }}
        >
          <Play size={13} />
        </button>
      )}
    </motion.div>
  )
}

export default function AgentStatusPanel() {
  const { collapsedPanels, togglePanel } = useAppStore()
  const collapsed = collapsedPanels.has('agents')
  const { data: agents = [] } = useAgents()
  const { data: status } = useSystemStatus()

  const healthyCount = agents.filter((a) => a.status === 'healthy').length
  const runningCount = agents.filter((a) => a.running).length

  return (
    <div className="hud-panel flex flex-col h-full overflow-hidden">
      {/* Header */}
      <button
        onClick={() => togglePanel('agents')}
        className="flex items-center justify-between px-5 py-4 border-b w-full"
        style={{ borderColor: 'var(--border)' }}
      >
        <div className="flex items-center gap-3">
          <Activity size={16} style={{ color: 'var(--accent)' }} />
          <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '18px' }}>
            Agent Grid
          </span>
          <span
            className="mono px-2 py-0.5 rounded font-semibold"
            style={{ background: 'var(--accent-muted)', color: 'var(--accent)', fontSize: '13px' }}
          >
            {healthyCount}/{agents.length}
          </span>
          {runningCount > 0 && (
            <span
              className="mono px-2 py-0.5 rounded font-semibold"
              style={{ background: 'rgba(0,200,83,0.15)', color: 'var(--risk-low)', border: '1px solid var(--risk-low)', fontSize: '13px' }}
            >
              {runningCount} running
            </span>
          )}
        </div>
        <ChevronDown
          size={15}
          style={{
            color: 'var(--text-dim)',
            transform: collapsed ? 'rotate(-90deg)' : 'rotate(0deg)',
            transition: 'transform 0.2s',
          }}
        />
      </button>

      {/* Agents list */}
      <div className="flex-1 overflow-y-auto">
        <motion.div
          animate={{ height: collapsed ? 0 : 'auto', opacity: collapsed ? 0 : 1 }}
          transition={{ type: 'spring', stiffness: 300, damping: 30 }}
          className="overflow-hidden"
        >
          <AnimatePresence initial={false}>
            {!collapsed && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex flex-col gap-2 px-4 py-3"
              >
                {agents.map((agent, i) => (
                  <AgentRow key={agent.agent_id} agent={agent} index={i} />
                ))}
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
      </div>

      {/* System metrics */}
      {status && (
        <div className="mt-auto border-t px-5 py-4 grid grid-cols-2 gap-3" style={{ borderColor: 'var(--border)' }}>
          {[
            { label: 'CPU', value: `${status.cpu_percent.toFixed(0)}%`, pct: status.cpu_percent },
            {
              label: 'RAM',
              value: `${status.memory_used_gb.toFixed(1)}G`,
              pct: (status.memory_used_gb / status.memory_total_gb) * 100,
            },
            {
              label: 'DISK',
              value: `${status.disk_used_gb.toFixed(0)}G`,
              pct: (status.disk_used_gb / status.disk_total_gb) * 100,
            },
            { label: 'THREATS', value: String(status.threat_count), pct: Math.min(status.threat_count * 5, 100) },
          ].map(({ label, value, pct }) => (
            <div key={label} className="flex flex-col gap-1.5">
              <div className="flex justify-between mono" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>
                <span>{label}</span>
                <span style={{ color: 'var(--accent)' }}>{value}</span>
              </div>
              <div className="h-1.5 rounded-full overflow-hidden" style={{ background: 'var(--bg-elevated)' }}>
                <motion.div
                  className="h-full rounded-full"
                  style={{ background: pct > 85 ? 'var(--risk-high)' : 'var(--accent)' }}
                  initial={{ width: 0 }}
                  animate={{ width: `${pct}%` }}
                  transition={{ duration: 0.6, ease: 'easeOut' }}
                />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
