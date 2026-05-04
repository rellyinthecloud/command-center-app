export default function HeaderSeverityBadge({ count, label, cssClass }: { count: number; label: string; cssClass: string }) {
  if (count === 0) return null
  return (
    <span className={`mono px-2 py-0.5 rounded font-bold ${cssClass}`} style={{ border: '1px solid', fontSize: '15px' }}>
      {count} {label}
    </span>
  )
}
