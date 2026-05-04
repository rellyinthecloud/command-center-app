import ParamLabel from './ParamLabel'
import ParamWrapper from './ParamWrapper'

export default function ParamDuration({ value, onChange }: { value: number; onChange: (v: number) => void }) {
  return (
    <ParamWrapper>
      <ParamLabel text="Duration (s)" />
      <input type="number" min={5} max={300} value={value} onChange={(e) => onChange(Number(e.target.value))}
        className="mono px-2.5 py-1.5 rounded border outline-none w-20 bg-transparent"
        style={{ color: 'var(--text-primary)', borderColor: 'var(--border)', fontSize: '14px' }} />
    </ParamWrapper>
  )
}
