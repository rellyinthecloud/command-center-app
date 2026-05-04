import { Search, X } from 'lucide-react'

export default function DeviceSearch({ value, onChange, onClear }: { value: string; onChange: (v: string) => void; onClear: () => void }) {
  return (
    <div className="flex items-center gap-2 px-4 py-2.5 border-b flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <Search size={13} style={{ color: 'var(--text-dim)', flexShrink: 0 }} />
      <input type="text" value={value} onChange={(e) => onChange(e.target.value)} placeholder="Search name, MAC, risk..."
        className="flex-1 bg-transparent outline-none mono placeholder-[var(--text-dim)]"
        style={{ color: 'var(--text-primary)', fontSize: '14px' }} />
      {value && <button onClick={onClear} style={{ color: 'var(--text-dim)' }} aria-label="Clear search"><X size={12} /></button>}
    </div>
  )
}
