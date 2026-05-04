export default function FilterTab({ id, label, active, onClick }: { id: string; label: string; active: boolean; onClick: () => void }) {
  return (
    <button onClick={onClick} className="mono px-2.5 py-1 rounded font-bold tracking-wider transition-colors"
      style={{ background: active ? 'var(--accent-muted)' : 'transparent', color: active ? 'var(--accent)' : 'var(--text-dim)', border: active ? '1px solid var(--border-bright)' : '1px solid transparent', fontSize: '13px' }}>
      {label}
    </button>
  )
}
