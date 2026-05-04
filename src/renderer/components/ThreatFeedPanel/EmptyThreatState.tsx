import { ShieldCheck } from 'lucide-react'

export default function EmptyThreatState() {
  return (
    <div className="flex flex-col items-center justify-center gap-3 px-5 py-10 text-center">
      <ShieldCheck size={40} style={{ color: 'var(--accent)', opacity: 0.15 }} />
      <span className="mono font-bold tracking-widest uppercase" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>NO THREATS LOGGED</span>
      <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '15px', opacity: 0.6 }}>System nominal — monitoring active</span>
    </div>
  )
}
