import type { ToolSchema } from './types'

export default function ToolSelector({ tools, selected, onChange }: { tools: ToolSchema[]; selected: string; onChange: (v: string) => void }) {
  return (
    <div className="flex flex-col gap-1.5">
      <span className="mono uppercase" style={{ color: 'var(--text-dim)', fontSize: '10px', letterSpacing: '0.1em' }}>TOOL</span>
      <select value={selected} onChange={(e) => onChange(e.target.value)} className="mono px-2.5 py-2 rounded border w-full hud-input"
        style={{ background: 'var(--bg-elevated)', color: 'var(--accent)', borderColor: 'var(--border-bright)', fontSize: '13px', outline: 'none' }}>
        {tools.map((t) => <option key={t.name} value={t.name}>{t.name}</option>)}
      </select>
    </div>
  )
}
