import type { ToolParam } from './types'
import ParamCheckbox from './ParamCheckbox'
import ParamSelect from './ParamSelect'
import ParamInterfaceSelect from './ParamInterfaceSelect'
import ParamMacSelect from './ParamMacSelect'
import ParamNumber from './ParamNumber'
import ParamText from './ParamText'

interface ParamControlProps { param: ToolParam; value: string; onChange: (v: string) => void; interfaces: string[]; macs: string[] }

export default function ParamControl({ param, value, onChange, interfaces, macs }: ParamControlProps) {
  if (param.ui_type === 'checkbox') return <ParamCheckbox param={param} value={value} onChange={onChange} />
  if (param.ui_type === 'select' && param.options.length > 0) return <ParamSelect param={param} value={value} onChange={onChange} options={param.options} />
  if (param.ui_type === 'interface_select') return <ParamInterfaceSelect value={value} onChange={onChange} interfaces={interfaces} />
  if (param.ui_type === 'mac_select') return <ParamMacSelect value={value} onChange={onChange} macs={macs} />
  if (param.ui_type === 'number') return <ParamNumber value={value} onChange={onChange} />
  return <ParamText param={param} value={value} onChange={onChange} />
}
