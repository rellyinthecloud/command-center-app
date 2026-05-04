import { Radio } from 'lucide-react'

export default function EmptyDeviceState() {
  return (
    <div className="flex flex-col items-center justify-center gap-3 px-5 py-10 text-center">
      <Radio size={40} style={{ color: 'var(--accent)', opacity: 0.15 }} />
      <span className="mono font-bold tracking-widest uppercase" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>NO DEVICES DETECTED</span>
      <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '15px', opacity: 0.6 }}>Run a scan from the Proximity view</span>
    </div>
  )
}
