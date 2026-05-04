export default function ScanTypeBadge({ type }: { type: string }) {
  return (
    <span className="mono font-bold flex-shrink-0" style={{ color: 'var(--risk-medium)', fontSize: '11px', letterSpacing: '0.06em' }}>
      {type.toUpperCase()}
    </span>
  )
}
