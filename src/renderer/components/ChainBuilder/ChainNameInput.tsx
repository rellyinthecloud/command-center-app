export default function ChainNameInput({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <input type="text" value={value} onChange={(e) => onChange(e.target.value)} placeholder="chain name (optional)"
      className="mono w-full bg-transparent px-2 py-1.5 rounded border hud-input"
      style={{ color: 'var(--text-primary)', borderColor: 'var(--border)', fontSize: '12px', outline: 'none' }} />
  )
}
