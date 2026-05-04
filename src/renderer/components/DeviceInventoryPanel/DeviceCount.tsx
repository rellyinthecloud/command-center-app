export default function DeviceCount({ count }: { count: number }) {
  return (
    <span className="mono px-2 py-0.5 rounded font-semibold"
      style={{ background: 'var(--accent-muted)', color: 'var(--accent)', fontSize: '15px' }}>
      {count}
    </span>
  )
}
