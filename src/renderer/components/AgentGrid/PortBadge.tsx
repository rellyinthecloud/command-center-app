export default function PortBadge({ port }: { port: number }) {
  return (
    <span className="mono flex-shrink-0" style={{ color: 'var(--text-dim)', fontSize: '11px' }}>
      :{port}
    </span>
  )
}
