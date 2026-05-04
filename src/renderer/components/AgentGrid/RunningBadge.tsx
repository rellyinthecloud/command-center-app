export default function RunningBadge({ count }: { count: number }) {
  if (count === 0) return null
  return (
    <span
      className="mono font-bold px-1.5 py-0.5 rounded"
      style={{ background: 'rgba(0,200,83,0.1)', color: 'var(--risk-low)', fontSize: '10px', border: '1px solid var(--risk-low)' }}
    >
      {count}▶
    </span>
  )
}
