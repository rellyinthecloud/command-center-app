export default function PromptInput({ value, onChange, disabled }: { value: string; onChange: (v: string) => void; disabled: boolean }) {
  return (
    <input type="text" value={value} onChange={(e) => onChange(e.target.value)} placeholder="Enter command..."
      disabled={disabled} data-command-input="true"
      className="flex-1 bg-transparent outline-none mono placeholder-[var(--text-dim)]"
      style={{ color: 'var(--text-primary)' }} />
  )
}
