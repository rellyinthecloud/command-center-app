export default function ParamNumber({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <input type="number" value={value} onChange={(e) => onChange(e.target.value)}
      className="mono px-2.5 py-1.5 rounded border w-24 bg-transparent hud-input"
      style={{ color: 'var(--text-primary)', borderColor: 'var(--border)', fontSize: '13px', outline: 'none' }} />
  )
}
