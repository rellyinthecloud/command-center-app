export default function RssiLabel({ rssi }: { rssi: number }) {
  return <span className="mono shrink-0" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>{rssi} dBm</span>
}
