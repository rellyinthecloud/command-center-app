import ReactECharts from 'echarts-for-react'
import { useDevices, useThreats, useAgents } from '../api/eventBridge'
import { RISK_COLORS, SEVERITY_COLORS } from '../types'

function ProtocolDonut() {
  const { data: devices = [] } = useDevices()
  const counts: Record<string, number> = {}
  for (const d of devices) {
    counts[d.protocol] = (counts[d.protocol] ?? 0) + 1
  }
  const data = Object.entries(counts).map(([name, value]) => ({ name: name.toUpperCase(), value }))

  return (
    <ReactECharts
      style={{ height: '120px' }}
      option={{
        backgroundColor: 'transparent',
        tooltip: { trigger: 'item', textStyle: { fontSize: 13 } },
        legend: { show: false },
        series: [{
          type: 'pie',
          radius: ['50%', '80%'],
          data: data.length > 0 ? data : [{ name: 'NONE', value: 1, itemStyle: { color: 'rgba(255,255,255,0.1)' } }],
          label: { show: false },
          itemStyle: {
            color: (p: { name: string }) => {
              const c: Record<string, string> = { WIFI: '#00ff9d', BLE: '#7c6fef', ETHERNET: '#4fc3f7', NONE: '#333' }
              return c[p.name] ?? '#666'
            },
          },
        }],
      }}
      notMerge
    />
  )
}

function ThreatBar() {
  const { data: threats = [] } = useThreats(200, undefined, true)
  const counts: Record<string, number> = { LOW: 0, MEDIUM: 0, HIGH: 0, CRITICAL: 0 }
  for (const t of threats) counts[t.severity] = (counts[t.severity] ?? 0) + 1

  return (
    <ReactECharts
      style={{ height: '100px' }}
      option={{
        backgroundColor: 'transparent',
        tooltip: { trigger: 'axis', textStyle: { fontSize: 13 } },
        grid: { top: 8, bottom: 24, left: 28, right: 8 },
        xAxis: {
          type: 'category',
          data: ['LOW', 'MED', 'HIGH', 'CRIT'],
          axisLabel: { color: 'rgba(255,255,255,0.35)', fontSize: 12, fontFamily: 'Space Mono' },
          axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
        },
        yAxis: {
          type: 'value',
          minInterval: 1,
          axisLabel: { color: 'rgba(255,255,255,0.35)', fontSize: 12, fontFamily: 'Space Mono' },
          splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } },
        },
        series: [{
          type: 'bar',
          data: [
            { value: counts.LOW, itemStyle: { color: SEVERITY_COLORS.LOW } },
            { value: counts.MEDIUM, itemStyle: { color: SEVERITY_COLORS.MEDIUM } },
            { value: counts.HIGH, itemStyle: { color: SEVERITY_COLORS.HIGH } },
            { value: counts.CRITICAL, itemStyle: { color: SEVERITY_COLORS.CRITICAL } },
          ],
          barMaxWidth: 28,
        }],
      }}
      notMerge
    />
  )
}

function AgentHealthBar() {
  const { data: agents = [] } = useAgents()
  const healthy = agents.filter((a) => a.status === 'healthy').length
  const unreachable = agents.length - healthy

  return (
    <ReactECharts
      style={{ height: '100px' }}
      option={{
        backgroundColor: 'transparent',
        tooltip: { trigger: 'item', textStyle: { fontSize: 13 } },
        series: [{
          type: 'pie',
          radius: ['50%', '80%'],
          data: [
            { name: 'Healthy', value: healthy, itemStyle: { color: '#00ff9d' } },
            { name: 'Offline', value: unreachable, itemStyle: { color: 'rgba(255,255,255,0.12)' } },
          ],
          label: { show: false },
        }],
      }}
      notMerge
    />
  )
}

function RiskDonut() {
  const { data: devices = [] } = useDevices()
  const counts: Record<string, number> = {}
  for (const d of devices) {
    counts[d.risk_level] = (counts[d.risk_level] ?? 0) + 1
  }
  const data = Object.entries(counts).map(([name, value]) => ({
    name,
    value,
    itemStyle: { color: RISK_COLORS[name as keyof typeof RISK_COLORS] ?? '#666' },
  }))

  return (
    <ReactECharts
      style={{ height: '100px' }}
      option={{
        backgroundColor: 'transparent',
        tooltip: { trigger: 'item', textStyle: { fontSize: 13 } },
        series: [{
          type: 'pie',
          radius: ['50%', '80%'],
          data: data.length > 0 ? data : [{ name: 'NONE', value: 1, itemStyle: { color: '#222' } }],
          label: { show: false },
        }],
      }}
      notMerge
    />
  )
}

export default function DataVizPanel() {
  const { data: devices = [] } = useDevices()
  const { data: threats = [] } = useThreats(200, undefined, true)
  const { data: agents = [] } = useAgents()

  const criticalThreats = threats.filter((t) => t.severity === 'CRITICAL' && !t.acknowledged).length
  const highRiskDevices = devices.filter((d) => d.risk_level === 'HIGH' || d.risk_level === 'CRITICAL').length
  const runningAgents = agents.filter((a) => a.running).length

  return (
    <div className="flex flex-col gap-3">
      {/* KPI cards */}
      <div className="grid grid-cols-3 gap-2">
        {[
          { label: 'Critical Threats', value: criticalThreats, color: criticalThreats > 0 ? 'var(--risk-critical)' : 'var(--text-dim)' },
          { label: 'High-Risk Devices', value: highRiskDevices, color: highRiskDevices > 0 ? 'var(--risk-high)' : 'var(--text-dim)' },
          { label: 'Agents Running', value: runningAgents, color: runningAgents > 0 ? 'var(--risk-low)' : 'var(--text-dim)' },
        ].map(({ label, value, color }) => (
          <div
            key={label}
            className="flex flex-col items-center gap-1 px-3 py-2.5 rounded"
            style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)' }}
          >
            <span className="mono font-bold" style={{ color, fontSize: '24px' }}>{value}</span>
            <span className="mono text-center" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>{label}</span>
          </div>
        ))}
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-2 gap-2">
        <div className="flex flex-col" style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 4 }}>
          <span className="mono px-3 pt-2.5" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>DEVICES / PROTOCOL</span>
          <ProtocolDonut />
        </div>
        <div className="flex flex-col" style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 4 }}>
          <span className="mono px-3 pt-2.5" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>DEVICE RISK</span>
          <RiskDonut />
        </div>
      </div>

      <div className="flex flex-col" style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 4 }}>
        <span className="mono px-3 pt-2.5" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>THREATS BY SEVERITY</span>
        <ThreatBar />
      </div>

      <div className="flex flex-col" style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 4 }}>
        <span className="mono px-3 pt-2.5" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>AGENT HEALTH</span>
        <AgentHealthBar />
      </div>
    </div>
  )
}
