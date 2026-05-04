import ParamLabel from './ParamLabel'
import ParamWrapper from './ParamWrapper'
import { inputStyle } from './constants'

interface Iface { name: string; wireless: boolean; up: boolean }

export default function ParamInterface({ value, onChange, ifaces }: { value: string; onChange: (v: string) => void; ifaces: Iface[] }) {
  return (
    <ParamWrapper>
      <ParamLabel text="Interface" />
      <select value={value} onChange={(e) => onChange(e.target.value)} className="mono px-2.5 py-1.5 rounded border outline-none" style={inputStyle}>
        {ifaces.map((i) => <option key={i.name} value={i.name}>{i.name}{i.wireless ? ' ⌀' : ''}{!i.up ? ' (down)' : ''}</option>)}
        {ifaces.length === 0 && <option value="wlan0">wlan0</option>}
      </select>
    </ParamWrapper>
  )
}
