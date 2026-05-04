import { motion } from 'framer-motion'
import { Crosshair, Network, Radio, Clock, Search, Settings } from 'lucide-react'
import { useAppStore, type ViewId } from '../store/useAppStore'
import WindowControls from './WindowControls'
import { useSystemStatus, useAgents } from '../api/eventBridge'
import { useCommsStore } from '../store/useCommsStore'
import { clsx } from 'clsx'

const VIEWS: { id: ViewId; label: string; icon: React.ReactNode; key: string }[] = [
  { id: 'mission',   label: 'MISSION',   icon: <Crosshair size={12} />, key: '1' },
  { id: 'topology',  label: 'TOPOLOGY',  icon: <Network size={12} />,   key: '2' },
  { id: 'heatmap',   label: 'PROXIMITY', icon: <Radio size={12} />,     key: '3' },
  { id: 'timeline',  label: 'TIMELINE',  icon: <Clock size={12} />,     key: '4' },
  { id: 'forensics', label: 'FORENSICS', icon: <Search size={12} />,    key: '5' },
]

export default function NavBar() {
  const { activeView, setView, sseConnected } = useAppStore()
  const { data: status } = useSystemStatus()
  const { data: agents = [] } = useAgents()
  const msgCount = useCommsStore((s) => s.messages.length)

  const healthyCount = agents.filter((a) => a.status === 'healthy').length
  const allHealthy = healthyCount === agents.length && agents.length > 0
  const criticalState = healthyCount < agents.length * 0.5

  return (
    <header
      className="flex items-center flex-shrink-0 select-none"
      style={{
        height: '44px',
        background: 'linear-gradient(180deg, #0d1f22 0%, var(--bg-base) 100%)',
        borderBottom: `1px solid var(--border)`,
        boxShadow: '0 1px 0 rgba(0,255,157,0.06), 0 4px 16px rgba(0,0,0,0.6)',
        WebkitAppRegion: 'drag' as unknown as undefined,
      }}
    >
      {/* ── Branding */}
      <div
        className="flex items-center gap-3 px-4 border-r flex-shrink-0"
        style={{
          borderColor: 'var(--border)',
          height: '100%',
          WebkitAppRegion: 'no-drag' as unknown as undefined,
        }}
      >
        {/* Logo mark */}
        <div className="relative flex-shrink-0" style={{ width: '22px', height: '22px' }}>
          <div
            className="absolute inset-0 rotate-45"
            style={{
              border: '1.5px solid var(--accent)',
              borderRadius: '2px',
              boxShadow: '0 0 6px rgba(0,255,157,0.5), inset 0 0 6px rgba(0,255,157,0.1)',
            }}
          />
          <div
            className="absolute rotate-45"
            style={{
              inset: '4px',
              border: '1px solid rgba(0,255,157,0.35)',
              borderRadius: '1px',
            }}
          />
        </div>

        <div className="flex flex-col" style={{ gap: '0px' }}>
          <span
            className="font-bold tracking-widest uppercase leading-none"
            style={{
              color: 'var(--accent)',
              fontFamily: 'var(--font-hud)',
              fontSize: '13px',
              letterSpacing: '0.2em',
              textShadow: '0 0 10px rgba(0,255,157,0.4)',
            }}
          >
            WISMAS
          </span>
          <span
            className="mono uppercase"
            style={{ color: 'var(--text-dim)', fontSize: '9px', letterSpacing: '0.1em' }}
          >
            C2 COMMAND CENTER
          </span>
        </div>
      </div>

      {/* ── Nav items */}
      <nav
        className="flex items-center h-full"
        style={{ WebkitAppRegion: 'no-drag' as unknown as undefined }}
      >
        {VIEWS.map((v) => {
          const active = activeView === v.id
          return (
            <button
              key={v.id}
              onClick={() => setView(v.id)}
              className="relative flex items-center gap-1.5 px-3 h-full transition-colors"
              style={{
                color: active ? 'var(--accent)' : 'var(--text-secondary)',
                fontFamily: 'var(--font-display)',
                fontSize: '12px',
                fontWeight: 700,
                letterSpacing: '0.1em',
                background: active ? 'linear-gradient(180deg, rgba(0,255,157,0.06) 0%, transparent 100%)' : 'transparent',
                borderRight: '1px solid var(--border-subtle)',
              }}
            >
              {v.icon}
              {v.label}
              {active && (
                <>
                  <motion.div
                    layoutId="nav-active-bar"
                    className="absolute bottom-0 left-0 right-0"
                    style={{ height: '2px', background: 'var(--accent)', boxShadow: '0 0 6px var(--accent)' }}
                    transition={{ type: 'spring', stiffness: 500, damping: 40 }}
                  />
                  <motion.div
                    layoutId="nav-active-fill"
                    className="absolute inset-0"
                    style={{ background: 'rgba(0,255,157,0.04)' }}
                    transition={{ type: 'spring', stiffness: 500, damping: 40 }}
                  />
                </>
              )}
            </button>
          )
        })}
      </nav>

      {/* ── Spacer */}
      <div className="flex-1" style={{ WebkitAppRegion: 'drag' as unknown as undefined } as React.CSSProperties} />

      {/* ── Status readouts */}
      <div
        className="flex items-center gap-0 flex-shrink-0"
        style={{ WebkitAppRegion: 'no-drag' as unknown as undefined }}
      >
        {status && (
          <>
            <StatusReadout
              label="CPU"
              value={`${status.cpu_percent.toFixed(0)}%`}
              alert={status.cpu_percent > 85}
              fill={status.cpu_percent / 100}
            />
            <StatusReadout
              label="MEM"
              value={`${((status.memory_used_gb / status.memory_total_gb) * 100).toFixed(0)}%`}
              alert={(status.memory_used_gb / status.memory_total_gb) > 0.9}
              fill={status.memory_used_gb / status.memory_total_gb}
            />
            <StatusReadout
              label="THREATS"
              value={String(status.threat_count)}
              alert={status.threat_count > 0}
            />
          </>
        )}

        {/* Agent fleet health */}
        <div
          className="flex items-center gap-1.5 px-3 border-l h-full"
          style={{ borderColor: 'var(--border)' }}
        >
          <div
            className="w-1\.5 h-1\.5 rounded-full animate-blink"
            style={{
              background: criticalState ? 'var(--risk-high)' : allHealthy ? 'var(--risk-low)' : 'var(--risk-medium)',
            }}
          />
          <span
            className="mono font-bold"
            style={{
              fontSize: '12px',
              color: criticalState ? 'var(--risk-high)' : allHealthy ? 'var(--risk-low)' : 'var(--risk-medium)',
            }}
          >
            {healthyCount}/{agents.length}
          </span>
          <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '11px' }}>AGT</span>
        </div>

        {/* Comms message count */}
        {msgCount > 0 && (
          <div
            className="flex items-center gap-1.5 px-3 border-l h-full"
            style={{ borderColor: 'var(--border)' }}
          >
            <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '11px' }}>COMMS</span>
            <span className="mono font-bold" style={{ color: 'var(--accent)', fontSize: '12px' }}>{msgCount}</span>
          </div>
        )}

        {/* SSE live indicator */}
        <div
          className="flex items-center gap-1.5 px-3 border-l h-full"
          style={{ borderColor: 'var(--border)' }}
          title={sseConnected ? 'Event stream connected' : 'Disconnected'}
        >
          <div
            className={clsx('rounded-full flex-shrink-0', sseConnected ? 'animate-blink' : '')}
            style={{
              width: '6px',
              height: '6px',
              background: sseConnected ? 'var(--accent)' : 'var(--risk-high)',
              boxShadow: sseConnected ? '0 0 4px rgba(0,255,157,0.6)' : 'none',
            }}
          />
          <span
            className="mono font-bold"
            style={{
              color: sseConnected ? 'var(--accent)' : 'var(--risk-high)',
              fontSize: '11px',
              letterSpacing: '0.08em',
            }}
          >
            {sseConnected ? 'LIVE' : 'DISC'}
          </span>
        </div>

        {/* Settings */}
        <button
          onClick={() => setView('settings')}
          className="relative flex items-center justify-center h-full px-3 border-l transition-colors"
          style={{
            borderColor: 'var(--border)',
            color: activeView === 'settings' ? 'var(--accent)' : 'var(--text-dim)',
          }}
          title="Settings"
        >
          <Settings size={14} />
        </button>
      </div>

      {/* ── Window controls */}
      <div
        className="flex-shrink-0"
        style={{ WebkitAppRegion: 'no-drag' as unknown as undefined }}
      >
        <WindowControls />
      </div>
    </header>
  )
}

// ── Inline status chip with fill bar ────────────────────────────────────────

function StatusReadout({
  label,
  value,
  alert = false,
  fill,
}: {
  label: string
  value: string
  alert?: boolean
  fill?: number
}) {
  const color = alert ? 'var(--risk-high)' : 'var(--accent)'
  return (
    <div
      className="flex flex-col justify-center px-3 border-l h-full gap-0"
      style={{ borderColor: 'var(--border)', minWidth: '52px' }}
    >
      <div className="flex items-baseline gap-1.5">
        <span className="mono uppercase" style={{ color: 'var(--text-dim)', fontSize: '10px', letterSpacing: '0.08em' }}>
          {label}
        </span>
        <span className="mono font-bold" style={{ color, fontSize: '13px' }}>
          {value}
        </span>
      </div>
      {fill !== undefined && (
        <div
          className="rounded-full overflow-hidden flex-shrink-0"
          style={{ height: '2px', background: 'var(--bg-elevated)', marginTop: '2px' }}
        >
          <div
            className="h-full rounded-full transition"
            style={{
              width: `${Math.min(fill * 100, 100)}%`,
              background: alert
                ? 'linear-gradient(90deg, var(--risk-medium), var(--risk-high))'
                : 'linear-gradient(90deg, var(--accent-dark), var(--accent))',
              boxShadow: alert ? 'none' : `0 0 4px ${color}`,
            }}
          />
        </div>
      )}
    </div>
  )
}
