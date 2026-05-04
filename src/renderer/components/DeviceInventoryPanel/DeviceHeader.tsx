import { HardDrive, Download } from 'lucide-react'
import DeviceCount from './DeviceCount'

export default function DeviceHeader({ count, onExport }: { count: number; onExport: () => void }) {
  return (
    <div className="flex items-center justify-between px-5 py-4 border-b w-full flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <div className="flex items-center gap-3">
        <HardDrive size={16} style={{ color: 'var(--accent)' }} />
        <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '20px' }}>Device Inventory</span>
        <DeviceCount count={count} />
      </div>
      <button onClick={onExport} title="Export CSV" className="p-1.5 rounded hover:bg-white/10 transition-colors"
        style={{ color: 'var(--text-dim)' }} aria-label="Export devices as CSV">
        <Download size={13} />
      </button>
    </div>
  )
}
