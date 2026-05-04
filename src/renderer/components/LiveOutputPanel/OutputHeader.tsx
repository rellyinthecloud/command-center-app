import { Terminal } from 'lucide-react'
import ProcessingIndicator from './ProcessingIndicator'
import ClearButton from './ClearButton'

export default function OutputHeader({ isPending, onClear }: { isPending: boolean; onClear: () => void }) {
  return (
    <div className="flex items-center gap-3 px-5 py-4 border-b flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <Terminal size={15} style={{ color: 'var(--accent)' }} />
      <span className="font-bold tracking-widest uppercase" style={{ color: 'var(--accent)', fontSize: '20px' }}>Mission Output</span>
      {isPending && <ProcessingIndicator />}
      <div className="flex-1" />
      <ClearButton onClick={onClear} />
    </div>
  )
}
