export default function AgentOfflineWarning({ agentId }: { agentId: string }) {
  return <div className="mono" style={{ color: 'var(--risk-high)', fontSize: '13px' }}>⚠ {agentId} is offline — starting automatically when scan runs</div>
}
