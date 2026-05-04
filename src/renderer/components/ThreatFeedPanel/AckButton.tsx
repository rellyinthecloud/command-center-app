import { CheckCheck } from 'lucide-react'
import { useAckThreat } from '../../api/eventBridge'

export default function AckButton({ threatId, acknowledged, acking }: { threatId: number; acknowledged: boolean; acking: boolean }) {
  const { mutate: ack } = useAckThreat()
  return (
    <button disabled={acking} onClick={() => ack(threatId)} title={acknowledged ? 'Unacknowledge' : 'Acknowledge'}
      className="flex-shrink-0 p-1.5 rounded opacity-0 group-hover:opacity-100 transition-opacity hover:bg-white/10 disabled:opacity-30"
      style={{ color: acknowledged ? 'var(--risk-low)' : 'var(--text-dim)', marginTop: 2 }}>
      <CheckCheck size={13} />
    </button>
  )
}
