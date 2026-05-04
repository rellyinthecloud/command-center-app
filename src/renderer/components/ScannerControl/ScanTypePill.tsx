import { Wifi, Bluetooth, ScanLine, Activity, Map, Radar, Layers, Monitor } from 'lucide-react'
import type { ScanTypeDef } from '../../types'
import { SCAN_UI } from './constants'

const SCAN_ICONS: Record<string, React.ReactNode> = {
  wifi:        <Wifi size={12} />,
  ble:         <Bluetooth size={12} />,
  all:         <ScanLine size={12} />,
  airodump:    <Radar size={12} />,
  nmap:        <Map size={12} />,
  bettercap:   <Layers size={12} />,
  tshark:      <Activity size={12} />,
  monitor_on:  <Monitor size={12} />,
  monitor_off: <Monitor size={12} />,
}

export default function ScanTypePill({ def, selected, available, onClick }: { def: ScanTypeDef; selected: boolean; available: boolean; onClick: () => void }) {
  const ui = SCAN_UI[def.type] ?? { color: 'var(--accent)' }
  const icon = SCAN_ICONS[def.type] ?? <Radar size={12} />
  return (
    <button onClick={onClick} title={`${def.agent_id}${!available ? ' — offline' : ''}`} disabled={!available}
      className="flex items-center gap-1 px-2 py-1 rounded font-semibold transition-all disabled:opacity-25"
      style={{ background: selected ? `${ui.color}20` : 'var(--bg-elevated)', color: selected ? ui.color : 'var(--text-dim)', borderWidth: '1px', borderStyle: 'solid', borderColor: selected ? ui.color : 'var(--border)', fontSize: '11px', boxShadow: selected ? `0 0 6px ${ui.color}30` : 'none' }}>
      {icon}
      <span className="mono uppercase" style={{ letterSpacing: '0.06em' }}>{def.type.replace(/_/g, ' ')}</span>
    </button>
  )
}
