export default function ParamLabel({ name, required, type }: { name: string; required: boolean; type: string }) {
  return (
    <div className="flex items-center gap-1.5">
      <span className="mono uppercase" style={{ color: 'var(--text-dim)', fontSize: '10px', letterSpacing: '0.08em' }}>{name}</span>
      {required && <span style={{ color: 'var(--risk-high)', fontSize: '11px' }}>*</span>}
      <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '10px', opacity: 0.4 }}>{type}</span>
    </div>
  )
}
