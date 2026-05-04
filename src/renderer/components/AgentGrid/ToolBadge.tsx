export default function ToolBadge({ count }: { count: number }) {
  if (count === 0) return null
  return (
    <span
      className="mono flex-shrink-0 px-1 rounded"
      title={`${count} tools`}
      style={{ background: 'var(--bg-elevated)', color: 'var(--text-dim)', fontSize: '10px', border: '1px solid var(--border)' }}
    >
      {count}t
    </span>
  )
}
