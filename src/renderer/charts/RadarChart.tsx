import { useMemo } from 'react'
import type { DeviceRecord } from '../types'
import { RISK_COLORS } from '../types'

interface RadarChartProps {
  devices: DeviceRecord[]
  width?: number
  height?: number
}

interface RadarMetric {
  label: string
  value: number
  max: number
}

export default function RadarChart({ devices, width = 300, height = 260 }: RadarChartProps) {
  const metrics: RadarMetric[] = useMemo(() => {
    const total = devices.length || 1
    const wifi = devices.filter((d) => d.protocol === 'wifi').length
    const ble = devices.filter((d) => d.protocol === 'ble').length
    const eth = devices.filter((d) => d.protocol === 'ethernet').length
    const trusted = devices.filter((d) => d.trusted).length
    const critical = devices.filter((d) => d.risk_level === 'CRITICAL').length
    const high = devices.filter((d) => d.risk_level === 'HIGH').length

    return [
      { label: 'WIFI', value: (wifi / total) * 100, max: 100 },
      { label: 'BLE', value: (ble / total) * 100, max: 100 },
      { label: 'ETH', value: (eth / total) * 100, max: 100 },
      { label: 'TRUST', value: (trusted / total) * 100, max: 100 },
      { label: 'RISK', value: Math.min(((critical + high) / total) * 100 * 2, 100), max: 100 },
      { label: 'ACTIVE', value: devices.length > 0 ? 100 : 0, max: 100 },
    ]
  }, [devices])

  const cx = width / 2
  const cy = height / 2 - 10
  const radius = Math.min(cx, cy) - 30
  const angleStep = (2 * Math.PI) / metrics.length

  // Generate polygon points
  const points = metrics.map((m, i) => {
    const angle = i * angleStep - Math.PI / 2
    const r = (m.value / m.max) * radius
    return [cx + r * Math.cos(angle), cy + r * Math.sin(angle)]
  })

  const pointString = points.map((p) => p.join(',')).join(' ')

  // Grid levels
  const levels = [0.2, 0.4, 0.6, 0.8, 1.0]

  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
      {/* Background grid */}
      {levels.map((level) => {
        const levelPoints = metrics.map((_, i) => {
          const angle = i * angleStep - Math.PI / 2
          const r = level * radius
          return [cx + r * Math.cos(angle), cy + r * Math.sin(angle)]
        })
        return (
          <polygon
            key={level}
            points={levelPoints.map((p) => p.join(',')).join(' ')}
            fill="none"
            stroke="rgba(0,255,157,0.1)"
            strokeWidth={0.5}
          />
        )
      })}

      {/* Axis lines */}
      {metrics.map((_, i) => {
        const angle = i * angleStep - Math.PI / 2
        const x2 = cx + radius * Math.cos(angle)
        const y2 = cy + radius * Math.sin(angle)
        return (
          <line
            key={i}
            x1={cx} y1={cy} x2={x2} y2={y2}
            stroke="rgba(0,255,157,0.12)"
            strokeWidth={0.5}
          />
        )
      })}

      {/* Data polygon */}
      <polygon
        points={pointString}
        fill="rgba(0,255,157,0.1)"
        stroke="var(--accent)"
        strokeWidth={1.5}
      />

      {/* Data points */}
      {points.map((p, i) => (
        <circle
          key={i}
          cx={p[0]} cy={p[1]} r={3}
          fill="var(--accent)"
          stroke="var(--bg-base)"
          strokeWidth={1.5}
        >
          <animate attributeName="r" values="3;4;3" dur="2s" repeatCount="indefinite" />
        </circle>
      ))}

      {/* Labels */}
      {metrics.map((m, i) => {
        const angle = i * angleStep - Math.PI / 2
        const labelR = radius + 18
        const x = cx + labelR * Math.cos(angle)
        const y = cy + labelR * Math.sin(angle)
        return (
          <text
            key={i}
            x={x} y={y}
            textAnchor="middle"
            dominantBaseline="middle"
            fill="rgba(122,168,154,0.7)"
            style={{ fontFamily: 'var(--font-mono)', fontSize: '11px', fontWeight: 700 }}
          >
            {m.label}
          </text>
        )
      })}
    </svg>
  )
}
