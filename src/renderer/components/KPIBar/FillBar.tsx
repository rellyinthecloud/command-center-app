export default function FillBar({ fill, alert }: { fill: number; alert: boolean }) {
  const gradient = alert
    ? 'linear-gradient(90deg, var(--risk-medium), var(--risk-high))'
    : 'linear-gradient(90deg, var(--accent-dark), var(--accent))'
  const color = alert ? 'var(--risk-high)' : 'var(--accent)'
  return (
    <div className="rounded-full overflow-hidden flex-shrink-0" style={{ height: '2px', background: 'var(--bg-elevated)', marginTop: '2px' }}>
      <div className="h-full rounded-full transition-all duration-700"
        style={{ width: `${Math.min(fill * 100, 100)}%`, background: gradient, boxShadow: alert ? 'none' : `0 0 4px ${color}55` }} />
    </div>
  )
}
