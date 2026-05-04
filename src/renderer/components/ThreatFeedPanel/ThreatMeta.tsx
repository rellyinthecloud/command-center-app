export default function ThreatMeta({ timestamp, agentId }: { timestamp: string; agentId: string }) {
  const ts = new Date(timestamp).toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' })
  return (
    <div className="flex items-center gap-2 flex-wrap">
      <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>{ts}</span>
      <span className="mono" style={{ color: 'var(--text-secondary)', fontSize: '15px' }}>[{agentId}]</span>
    </div>
  )
}
