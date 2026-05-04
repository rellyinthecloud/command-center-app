import ReactECharts from 'echarts-for-react'
import { useMemo } from 'react'
import type { DeviceRecord } from '../types'
import { RISK_COLORS } from '../types'

interface Props {
  devices: DeviceRecord[]
  onDeviceClick?: (mac: string) => void
}

function rssiToRadius(rssi: number): number {
  return Math.max(0.05, Math.min(0.95, (-rssi - 30) / 70))
}

export default function RssiHeatmap({ devices, onDeviceClick }: Props) {
  const scatterData = useMemo(() => {
    return devices.map((d, i) => {
      const r = rssiToRadius(d.rssi)
      const angle = (i * 137.508) % 360
      const rad = (angle * Math.PI) / 180
      const x = 0.5 + r * 0.45 * Math.cos(rad)
      const y = 0.5 + r * 0.45 * Math.sin(rad)
      return {
        value: [x, y, d.rssi],
        mac: d.mac,
        name: d.name || d.mac,
        risk: d.risk_level,
        color: RISK_COLORS[d.risk_level],
        symbolSize: Math.max(12, 30 - r * 18),
      }
    })
  }, [devices])

  const option = {
    backgroundColor: 'transparent',
    animation: true,
    grid: { top: 24, bottom: 24, left: 24, right: 24 },
    xAxis: { type: 'value', min: 0, max: 1, show: false },
    yAxis: { type: 'value', min: 0, max: 1, show: false },
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(10,20,16,0.95)',
      borderColor: 'rgba(0,255,157,0.3)',
      textStyle: { color: '#e8f5f0', fontFamily: 'Space Mono, monospace', fontSize: 13 },
      formatter: (params: { data: { name: string; mac?: string; value: number[] } }) => {
        const d = params.data
        return `<b>${d.name}</b><br/>${d.value[2]} dBm`
      },
    },
    graphic: [
      {
        type: 'text',
        left: '50%',
        top: '50%',
        style: {
          text: '◉ YOU',
          fill: '#00ff9d',
          fontSize: 13,
          fontFamily: 'Space Mono, monospace',
          fontWeight: 700,
          textAlign: 'center',
          textVerticalAlign: 'middle',
        },
        z: 100,
      },
      ...[-30, -55, -70, -85].map((db, i) => ({
        type: 'text',
        left: '50%',
        top: `${12 + i * 21}%`,
        style: {
          text: `${db} dBm`,
          fill: 'rgba(122,168,154,0.4)',
          fontSize: 12,
          fontFamily: 'Space Mono, monospace',
          textAlign: 'center',
        },
      })),
    ],
    series: [
      {
        type: 'scatter',
        cursor: 'pointer',
        data: scatterData.map((d) => ({
          value: d.value,
          mac: d.mac,
          name: d.name,
          symbol: 'circle',
          symbolSize: d.symbolSize,
          itemStyle: {
            color: d.color,
            borderColor: d.color,
            borderWidth: 1.5,
            shadowColor: d.color,
            shadowBlur: 10,
          },
          label: {
            show: true,
            formatter: () => d.name.slice(0, 12),
            position: 'right',
            fontSize: 12,
            fontFamily: 'Space Mono, monospace',
            color: 'rgba(232,245,240,0.7)',
          },
          emphasis: {
            itemStyle: { shadowBlur: 24, borderWidth: 2 },
            label: { show: true, fontSize: 13 },
          },
        })),
        z: 10,
      },
      {
        type: 'scatter',
        data: [{ value: [0.5, 0.5] }],
        symbolSize: 16,
        itemStyle: { color: '#00ff9d', shadowColor: '#00ff9d', shadowBlur: 24 },
        z: 20,
      },
    ],
  }

  const handleEvents = {
    click: (params: { data?: { mac?: string } }) => {
      if (params.data?.mac && onDeviceClick) {
        onDeviceClick(params.data.mac)
      }
    },
  }

  return (
    <ReactECharts
      option={option}
      onEvents={handleEvents}
      style={{ height: '100%', width: '100%' }}
      opts={{ renderer: 'svg' }}
    />
  )
}
