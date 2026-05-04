import ParamLabel from './ParamLabel'
import ParamWrapper from './ParamWrapper'
import { inputStyle, NMAP_PROFILES } from './constants'

export default function ParamNmapProfile({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <ParamWrapper>
      <ParamLabel text="Profile" />
      <select value={value} onChange={(e) => onChange(e.target.value)} className="mono px-2.5 py-1.5 rounded border outline-none" style={inputStyle}>
        {NMAP_PROFILES.map((p) => <option key={p} value={p}>{p}</option>)}
      </select>
    </ParamWrapper>
  )
}
