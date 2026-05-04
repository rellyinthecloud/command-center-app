export default function ChainCountBadge({ count }: { count: number }) {
  if (count === 0) return null
  return (
    <span className="mono px-1 rounded font-bold ml-0.5" style={{ background: 'var(--accent-muted)', color: 'var(--accent)', fontSize: '11px' }}>
      {count}
    </span>
  )
}
