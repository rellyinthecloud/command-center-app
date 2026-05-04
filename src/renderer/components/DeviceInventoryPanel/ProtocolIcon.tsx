import { Wifi, Bluetooth, EthernetPort } from 'lucide-react'
import type { Protocol } from '../../types'

const ICONS: Record<Protocol, React.ReactNode> = {
  wifi: <Wifi size={14} />,
  ble: <Bluetooth size={14} />,
  ethernet: <EthernetPort size={14} />,
}

export default function ProtocolIcon({ protocol }: { protocol: Protocol }) {
  return <span style={{ color: 'var(--text-secondary)', flexShrink: 0 }}>{ICONS[protocol]}</span>
}
