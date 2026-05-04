export default function AgentCounter({ ready, total }: { ready: number; total: number }) {
  return (
    <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '12px' }}>
      <span style={{ color: 'var(--accent)' }}>{ready}</span>/{total}
    </span>
  )
}
