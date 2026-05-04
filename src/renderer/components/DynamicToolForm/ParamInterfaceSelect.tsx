import { selectStyle } from './constants'

export default function ParamInterfaceSelect({ value, onChange, interfaces }: { value: string; onChange: (v: string) => void; interfaces: string[] }) {
  return (
    <select value={value} onChange={(e) => onChange(e.target.value)} className="mono px-2.5 py-1.5 rounded border outline-none" style={selectStyle}>
      {interfaces.map((i) => <option key={i} value={i}>{i}</option>)}
      {interfaces.length === 0 && <option value="wlan0">wlan0</option>}
    </select>
  )
}
