import { Link2 } from 'lucide-react'

export default function ChainHeader({ stepCount, onClear }: { stepCount: number; onClear: () => void }) {
  return (
    <div className="flex items-center gap-2 px-3 py-2 border-b flex-shrink-0"
      style={{ borderColor: 'var(--border)', background: 'linear-gradient(180deg, rgba(0,255,157,0.03) 0%, transparent 100%)' }}>
      <Link2 size={12} style={{ color: 'var(--accent)' }} />
      <span className="font-bold uppercase" style={{ color: 'var(--accent)', fontSize: '11px', fontFamily: 'var(--font-hud)', letterSpacing: '0.12em' }}>Chain</span>
      <span className="mono px-1.5 py-0.5 rounded"
        style={{ background: stepCount > 0 ? 'var(--accent-muted)' : 'var(--bg-elevated)', color: stepCount > 0 ? 'var(--accent)' : 'var(--text-dim)', fontSize: '10px', border: '1px solid var(--border)' }}>
        {stepCount}
      </span>
      <div className="flex-1" />
      {stepCount > 0 && (
        <button onClick={onClear} className="mono px-1.5 py-0.5 rounded hover:bg-red-900/20 transition-colors"
          style={{ color: 'var(--text-dim)', border: '1px solid var(--border)', fontSize: '10px' }}>
          clear
        </button>
      )}
    </div>
  )
}
