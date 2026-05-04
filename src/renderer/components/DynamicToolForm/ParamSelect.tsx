import type { ToolParam } from './types'
import { selectStyle } from './constants'

export default function ParamSelect({ param, value, onChange, options }: { param: ToolParam; value: string; onChange: (v: string) => void; options: string[] }) {
  return (
    <select value={value} onChange={(e) => onChange(e.target.value)} className="mono px-2.5 py-1.5 rounded border outline-none" style={selectStyle}>
      {options.map((o) => <option key={o} value={o}>{o}</option>)}
    </select>
  )
}
