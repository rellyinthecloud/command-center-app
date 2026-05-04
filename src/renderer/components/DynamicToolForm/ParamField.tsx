import type { ToolParam } from './types'
import ParamLabel from './ParamLabel'
import ParamControl from './ParamControl'

interface ParamFieldProps { param: ToolParam; value: string; onChange: (v: string) => void; interfaces: string[]; macs: string[] }

export default function ParamField({ param, value, onChange, interfaces, macs }: ParamFieldProps) {
  return (
    <div className="flex flex-col gap-1">
      <ParamLabel name={param.name} required={param.required} type={param.type} />
      <ParamControl param={param} value={value} onChange={onChange} interfaces={interfaces} macs={macs} />
    </div>
  )
}
