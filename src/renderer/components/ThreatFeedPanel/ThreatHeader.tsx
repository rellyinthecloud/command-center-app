import { ShieldAlert, Download } from 'lucide-react'
import HeaderSeverityBadge from './HeaderSeverityBadge'

interface ThreatHeaderProps { critCount: number; highCount: number; onExport: () => void }

export default function ThreatHeader({ critCount, highCount, onExport }: ThreatHeaderProps) {
  return (
    <div className="flex items-center justify-between px-5 py-4 border-b w-full flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <div className="flex items-center gap-3">
        <ShieldAlert size={16} style={{ color: critCount > 0 ? 'var(--risk-critical)' : 'var(--accent)' }} />
        <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '20px' }}>Threat Feed</span>
        <HeaderSeverityBadge count={critCount} label="CRIT" cssClass="badge-critical" />
        <HeaderSeverityBadge count={highCount} label="HIGH" cssClass="badge-high" />
      </div>
      <button onClick={onExport} title="Export CSV" className="p-1.5 rounded hover:bg-white/10 transition-colors" style={{ color: 'var(--text-dim)' }}>
        <Download size={13} />
      </button>
    </div>
  )
}
