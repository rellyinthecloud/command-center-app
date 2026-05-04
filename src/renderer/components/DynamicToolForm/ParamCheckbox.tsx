import type { ToolParam } from './types'

export default function ParamCheckbox({ param, value, onChange }: { param: ToolParam; value: string; onChange: (v: string) => void }) {
  return (
    <label className="flex items-center gap-2 cursor-pointer">
      <input type="checkbox" checked={value === 'true'} onChange={(e) => onChange(e.target.checked ? 'true' : 'false')}
        className="w-4 h-4 rounded" style={{ accentColor: 'var(--accent)' }} />
      <span style={{ color: 'var(--text-secondary)', fontSize: '14px' }}>{param.name}</span>
    </label>
  )
}
