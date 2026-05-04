import { useSystemStatus, useAgents, useScanStatus } from '../../api/eventBridge'
import Divider from './Divider'
import FillChip from './FillChip'
import StatChip from './StatChip'
import ScanIndicator from './ScanIndicator'
import MissionClock from './MissionClock'

export default function KPIBar() {
  const { data: status } = useSystemStatus()
  const { data: agents = [] } = useAgents()
  const { data: scanStatus } = useScanStatus()

  const running = agents.filter((a) => a.running).length
  const activeScans = scanStatus?.scans.filter((s) => s.status === 'running') ?? []
  const scanning = activeScans.length > 0

  return (
    <div className="flex items-center flex-shrink-0 overflow-x-auto"
      style={{ height: '36px', background: 'linear-gradient(180deg, var(--bg-surface) 0%, var(--bg-base) 100%)', borderBottom: '1px solid var(--border)' }}>
      {status ? (
        <>
          <FillChip label="DISK" value={`${status.disk_used_gb.toFixed(0)}/${status.disk_total_gb.toFixed(0)}G`}
            fill={status.disk_used_gb / status.disk_total_gb} alert={(status.disk_used_gb / status.disk_total_gb) > 0.9} />
          <Divider />
          <StatChip label="DEV" value={status.device_count} color="var(--accent)" />
          <Divider />
        </>
      ) : (
        <>
          <StatChip label="DISK" value="—" color="var(--text-dim)" />
          <Divider />
        </>
      )}
      <StatChip label="RUNNING" value={running > 0 ? `${running} agt` : '—'} color={running > 0 ? 'var(--risk-low)' : 'var(--text-dim)'} />
      <Divider />
      {scanning ? <ScanIndicator scans={activeScans} /> : <StatChip label="SCAN" value="idle" color="var(--text-dim)" />}
      <div className="flex-1" />
      <Divider />
      <MissionClock />
    </div>
  )
}
