export default function AgentName({ name, reachable }: { name: string; reachable: boolean }) {
  const display = name.replace('Agent', '').replace('Orchestrator', 'Orch').trim()
  return (
    <span
      className="flex-1 truncate"
      title={name}
      style={{
        color: reachable ? 'var(--text-primary)' : 'var(--text-dim)',
        fontSize: '13px',
        fontWeight: reachable ? 500 : 400,
      }}
    >
      {display}
    </span>
  )
}
