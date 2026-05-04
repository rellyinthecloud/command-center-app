import { motion } from 'framer-motion'

interface HUDSkeletonProps {
  count?: number
  lines?: number
  className?: string
}

export default function HUDSkeleton({ count = 1, lines = 3, className = '' }: HUDSkeletonProps) {
  return (
    <div className={`flex flex-col gap-3 ${className}`}>
      {Array.from({ length: count }).map((_, groupIdx) => (
        <div key={groupIdx} className="flex flex-col gap-2 p-4 rounded" style={{ background: 'var(--bg-elevated)' }}>
          {/* Header row */}
          <div className="flex items-center gap-3">
            <div
              className="rounded-sm flex-shrink-0"
              style={{
                width: 14, height: 14,
                background: 'var(--border)',
                animation: 'pulse-soft 2s ease-in-out infinite',
                animationDelay: `${groupIdx * 0.15}s`,
              }}
            />
            <div
              className="rounded-sm"
              style={{
                width: 120, height: 12,
                background: 'var(--border)',
                animation: 'pulse-soft 2s ease-in-out infinite',
                animationDelay: `${groupIdx * 0.15 + 0.05}s`,
              }}
            />
          </div>
          {/* Lines */}
          {Array.from({ length: lines }).map((_, lineIdx) => (
            <div
              key={lineIdx}
              className="rounded-sm"
              style={{
                width: `${60 + Math.random() * 40}%`,
                height: 10,
                background: 'var(--border)',
                animation: 'pulse-soft 2s ease-in-out infinite',
                animationDelay: `${groupIdx * 0.15 + 0.1 + lineIdx * 0.08}s`,
                opacity: 0.7,
              }}
            />
          ))}
        </div>
      ))}
    </div>
  )
}
