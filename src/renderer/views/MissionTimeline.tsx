import { motion } from 'framer-motion'
import { Clock, Activity } from 'lucide-react'
import TimelineChart from '../charts/TimelineChart'
import { useLogs } from '../api/eventBridge'

const LEVEL_COLORS: Record<string, string> = {
  info:    '#00ff9d',
  warning: '#ff9800',
  error:   '#f44336',
  debug:   '#4a6b60',
}

const LEVEL_LABELS: Record<string, string> = {
  info: 'INFO', warning: 'WARN', error: 'ERR', debug: 'DBG',
}

export default function MissionTimeline() {
  const { data: logs = [] } = useLogs(300)

  const counts = logs.reduce<Record<string, number>>((acc, l) => {
    acc[l.level] = (acc[l.level] ?? 0) + 1
    return acc
  }, {})

  const agentCounts = logs.reduce<Record<string, number>>((acc, l) => {
    acc[l.agent_id] = (acc[l.agent_id] ?? 0) + 1
    return acc
  }, {})

  return (
    <div className="flex flex-col h-full p-5 gap-4">
      {/* View title */}
      <div
        className="flex items-center gap-3 flex-shrink-0"
        style={{ borderBottom: '1px solid var(--border)', paddingBottom: '14px' }}
      >
        <Clock size={18} style={{ color: 'var(--accent)' }} />
        <span
          className="font-bold tracking-widest uppercase"
          style={{ color: 'var(--accent)', fontSize: '22px', fontFamily: 'var(--font-display)' }}
        >
          Mission Timeline
        </span>
        <div className="flex-1" />
        {/* Level legend */}
        <div className="flex items-center gap-5">
          {Object.entries(LEVEL_COLORS).map(([level, color]) => (
            <span key={level} className="flex items-center gap-2 mono" style={{ color, fontSize: '15px' }}>
              <span style={{ width: 18, height: 3, background: color, display: 'inline-block', borderRadius: 2 }} />
              {LEVEL_LABELS[level]}
              {counts[level] != null && (
                <span style={{ color: 'rgba(255,255,255,0.35)', fontSize: '13px' }}>
                  ({counts[level]})
                </span>
              )}
            </span>
          ))}
        </div>
      </div>

      {/* Two-column body */}
      <div className="flex gap-4 flex-1 min-h-0">
        {/* Main chart — takes 65% */}
        <motion.div
          initial={{ opacity: 0, x: -12 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.4 }}
          className="hud-panel overflow-hidden p-4"
          style={{ flex: '0 0 65%' }}
        >
          {logs.length === 0 ? (
            <div className="flex items-center justify-center h-full mono" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>
              NO LOG EVENTS YET — SEND A COMMAND
            </div>
          ) : (
            <TimelineChart logs={logs} />
          )}
        </motion.div>

        {/* Right sidebar — 35% */}
        <div className="flex flex-col gap-4 min-h-0" style={{ flex: '1' }}>
          {/* Agent event counts */}
          <motion.div
            initial={{ opacity: 0, x: 12 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.4, delay: 0.08 }}
            className="hud-panel px-5 py-4 flex-shrink-0"
          >
            <div className="flex items-center gap-3 mb-4">
              <Activity size={14} style={{ color: 'var(--accent)' }} />
              <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '20px' }}>
                Event Activity
              </span>
            </div>
            <div className="flex flex-col gap-2">
              {Object.entries(agentCounts)
                .sort((a, b) => b[1] - a[1])
                .map(([agent, count]) => {
                  const maxCount = Math.max(...Object.values(agentCounts))
                  const pct = (count / maxCount) * 100
                  return (
                    <div key={agent} className="flex flex-col gap-1">
                      <div className="flex justify-between mono" style={{ fontSize: '15px' }}>
                        <span style={{ color: 'var(--text-secondary)' }}>
                          {agent.replace(/_/g, ' ').toUpperCase()}
                        </span>
                        <span style={{ color: 'var(--accent)' }}>{count}</span>
                      </div>
                      <div className="h-1.5 rounded-full overflow-hidden" style={{ background: 'var(--bg-elevated)' }}>
                        <motion.div
                          className="h-full rounded-full"
                          style={{ background: 'var(--accent)' }}
                          initial={{ width: 0 }}
                          animate={{ width: `${pct}%` }}
                          transition={{ duration: 0.6, ease: 'easeOut' }}
                        />
                      </div>
                    </div>
                  )
                })}
            </div>
          </motion.div>

          {/* Recent event feed — fills remaining height */}
          <motion.div
            initial={{ opacity: 0, x: 12 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.4, delay: 0.14 }}
            className="hud-panel flex flex-col overflow-hidden flex-1 min-h-0"
          >
            <div
              className="px-5 py-4 border-b font-bold tracking-widest uppercase flex-shrink-0"
              style={{ color: 'var(--accent)', borderColor: 'var(--border)', fontSize: '20px' }}
            >
              Recent Events
            </div>
            <div className="flex-1 overflow-y-auto">
              {logs.slice(0, 60).map((log) => (
                <div
                  key={log.id}
                  className="flex items-start gap-3 px-5 py-4 border-b"
                  style={{ borderColor: 'var(--border)' }}
                >
                  <span
                    className="mono flex-shrink-0"
                    style={{ color: LEVEL_COLORS[log.level] ?? 'var(--accent)', fontSize: '14px', marginTop: 1 }}
                  >
                    {LEVEL_LABELS[log.level] ?? log.level.toUpperCase()}
                  </span>
                  <div className="flex flex-col flex-1 min-w-0 gap-0.5">
                    {/* Message — inherits body */}
                    <span className="truncate" style={{ color: 'var(--text-primary)' }}>
                      {log.message}
                    </span>
                    <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '14px' }}>
                      {new Date(log.timestamp).toLocaleTimeString('en-US', { hour12: false })}
                      {' · '}
                      {log.agent_id.replace(/_/g, '-')}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  )
}
