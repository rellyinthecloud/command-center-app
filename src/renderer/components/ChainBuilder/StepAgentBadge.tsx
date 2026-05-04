export default function StepAgentBadge({ agentId }: { agentId: string }) {
  return (
    <span className="mono flex-shrink-0 px-1 rounded" style={{ color: 'var(--text-dim)', fontSize: '10px', background: 'var(--bg-base)' }}>
      {agentId}
    </span>
  )
}
