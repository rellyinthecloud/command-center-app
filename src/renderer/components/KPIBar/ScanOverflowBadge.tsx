export default function ScanOverflowBadge({ count }: { count: number }) {
  if (count === 0) return null
  return <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '11px' }}>+{count}</span>
}
