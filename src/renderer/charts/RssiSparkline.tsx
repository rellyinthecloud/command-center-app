import ReactECharts from 'echarts-for-react'
import { useMemo } from 'react'

interface Props {
  rssi: number
}

export default function RssiSparkline({ rssi }: Props) {
  // Simulate a historical signal based on current value with jitter
  const data = useMemo(() => {
    const base = rssi
    return Array.from({ length: 20 }, (_, i) =>
      Math.round(base + (Math.random() - 0.5) * 8 - i * 0.2),
    )
  }, [rssi])

  const option = {
    backgroundColor: 'transparent',
    grid: { top: 4, bottom: 4, left: 4, right: 4 },
    xAxis: { type: 'category', show: false, data: data.map((_, i) => i) },
    yAxis: {
      type: 'value',
      show: false,
      min: -100,
      max: -20,
    },
    series: [
      {
        type: 'line',
        data,
        smooth: true,
        symbol: 'none',
        lineStyle: { color: '#00ff9d', width: 1.5 },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(0,255,157,0.3)' },
              { offset: 1, color: 'rgba(0,255,157,0.02)' },
            ],
          },
        },
      },
    ],
  }

  return <ReactECharts option={option} style={{ height: '60px', width: '100%' }} opts={{ renderer: 'svg' }} />
}
