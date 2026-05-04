import { selectStyle } from './constants'

export default function ParamMacSelect({ value, onChange, macs }: { value: string; onChange: (v: string) => void; macs: string[] }) {
  return (
    <select value={value} onChange={(e) => onChange(e.target.value)} className="mono px-2.5 py-1.5 rounded border outline-none" style={selectStyle}>
      <option value="">— select device —</option>
      {macs.map((m) => <option key={m} value={m}>{m}</option>)}
    </select>
  )
}
