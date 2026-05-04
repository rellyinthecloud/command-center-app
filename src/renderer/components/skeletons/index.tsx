import { motion } from 'framer-motion'

export function PanelSkeleton({ rows = 6 }: { rows?: number }) {
  return (
    <div className="hud-panel flex flex-col h-full overflow-hidden animate-pulse">
      {/* Header skeleton */}
      <div className="flex items-center gap-3 px-5 py-4 border-b" style={{ borderColor: 'var(--border)' }}>
        <div className="w-4 h-4 rounded" style={{ background: 'var(--bg-elevated)' }} />
        <div className="h-5 rounded w-32" style={{ background: 'var(--bg-elevated)' }} />
        <div className="flex-1" />
        <div className="h-4 rounded w-12" style={{ background: 'var(--bg-elevated)' }} />
      </div>
      {/* Row skeletons */}
      <div className="flex-1 overflow-hidden">
        {Array.from({ length: rows }).map((_, i) => (
          <div
            key={i}
            className="flex items-center gap-3 px-5 py-4 border-b"
            style={{ borderColor: 'var(--border)' }}
          >
            <div className="w-2 h-10 rounded-full" style={{ background: 'var(--bg-elevated)' }} />
            <div className="flex flex-col gap-2 flex-1">
              <div className="h-4 rounded w-3/4" style={{ background: 'var(--bg-elevated)' }} />
              <div className="h-3 rounded w-1/2" style={{ background: 'var(--bg-elevated)' }} />
            </div>
            <div className="h-4 rounded w-16" style={{ background: 'var(--bg-elevated)' }} />
          </div>
        ))}
      </div>
    </div>
  )
}

export function AgentStatusSkeleton() {
  return <PanelSkeleton rows={5} />
}

export function ThreatFeedSkeleton() {
  return <PanelSkeleton rows={6} />
}

export function DeviceInventorySkeleton() {
  return <PanelSkeleton rows={8} />
}

export function LiveOutputSkeleton() {
  return (
    <div className="hud-panel flex flex-col h-full overflow-hidden animate-pulse">
      <div className="flex items-center gap-3 px-5 py-4 border-b" style={{ borderColor: 'var(--border)' }}>
        <div className="w-4 h-4 rounded" style={{ background: 'var(--bg-elevated)' }} />
        <div className="h-5 rounded w-28" style={{ background: 'var(--bg-elevated)' }} />
        <div className="flex-1" />
        <div className="h-4 rounded w-4" style={{ background: 'var(--bg-elevated)' }} />
      </div>
      <div className="flex-1 p-5 flex flex-col gap-2">
        {Array.from({ length: 12 }).map((_, i) => (
          <div
            key={i}
            className="h-4 rounded"
            style={{
              background: 'var(--bg-elevated)',
              width: `${60 + Math.random() * 40}%`,
              opacity: 1 - i * 0.06,
            }}
          />
        ))}
      </div>
      <div className="flex items-center gap-4 px-5 py-4 border-t" style={{ borderColor: 'var(--border)' }}>
        <div className="h-4 rounded w-4" style={{ background: 'var(--bg-elevated)' }} />
        <div className="h-8 rounded flex-1" style={{ background: 'var(--bg-elevated)' }} />
        <div className="h-8 rounded w-8" style={{ background: 'var(--bg-elevated)' }} />
      </div>
    </div>
  )
}

export function ForensicsSkeleton() {
  return (
    <div className="flex h-full gap-4 animate-pulse">
      <div className="flex flex-col gap-4 w-80 flex-shrink-0">
        <div className="hud-panel px-5 py-4 h-16" style={{ background: 'var(--bg-elevated)' }} />
        <div className="hud-panel flex-1" style={{ background: 'var(--bg-elevated)' }} />
      </div>
      <div className="flex-1 hud-panel" style={{ background: 'var(--bg-elevated)' }} />
    </div>
  )
}

export function ChartSkeleton({ height = 200 }: { height?: number }) {
  return (
    <div className="hud-panel animate-pulse flex items-end gap-1 px-4" style={{ height }}>
      {Array.from({ length: 20 }).map((_, i) => (
        <div
          key={i}
          className="flex-1 rounded-t"
          style={{
            background: 'var(--bg-elevated)',
            height: `${20 + Math.random() * 70}%`,
          }}
        />
      ))}
    </div>
  )
}
