import type { ToolParam } from './types'

export default function ParamText({ param, value, onChange }: { param: ToolParam; value: string; onChange: (v: string) => void }) {
  return (
    <input type="text" value={value} onChange={(e) => onChange(e.target.value)}
      placeholder={param.required ? param.name : `${param.name} (optional)`}
      className="mono px-2.5 py-1.5 rounded border bg-transparent flex-1 min-w-0 hud-input"
      style={{ color: 'var(--text-primary)', borderColor: 'var(--border)', fontSize: '13px', outline: 'none' }} />
  )
}
