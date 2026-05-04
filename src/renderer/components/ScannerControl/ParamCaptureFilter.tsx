import ParamLabel from './ParamLabel'
import ParamWrapper from './ParamWrapper'

export default function ParamCaptureFilter({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <ParamWrapper>
      <ParamLabel text="BPF Filter" />
      <input type="text" value={value} onChange={(e) => onChange(e.target.value)} placeholder="e.g. port 80"
        className="mono px-2.5 py-1.5 rounded border outline-none bg-transparent"
        style={{ color: 'var(--text-primary)', borderColor: 'var(--border)', fontSize: '14px', minWidth: '160px' }} />
    </ParamWrapper>
  )
}
