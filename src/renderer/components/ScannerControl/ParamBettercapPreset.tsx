import ParamLabel from './ParamLabel'
import ParamWrapper from './ParamWrapper'
import { inputStyle, BETTERCAP_PRESETS } from './constants'

export default function ParamBettercapPreset({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <ParamWrapper>
      <ParamLabel text="Preset" />
      <select value={value} onChange={(e) => onChange(e.target.value)} className="mono px-2.5 py-1.5 rounded border outline-none" style={inputStyle}>
        {BETTERCAP_PRESETS.map((p) => <option key={p} value={p}>{p}</option>)}
      </select>
    </ParamWrapper>
  )
}
