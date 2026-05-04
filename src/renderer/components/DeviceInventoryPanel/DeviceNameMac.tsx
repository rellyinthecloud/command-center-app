export default function DeviceNameMac({ name, mac }: { name: string; mac: string }) {
  return (
    <div className="flex flex-col flex-1 min-w-0 gap-0.5">
      <span className="truncate font-medium" style={{ color: 'var(--text-primary)' }}>{name || 'Unknown'}</span>
      <span className="mono truncate" style={{ color: 'var(--text-dim)', fontSize: '15px' }}>{mac}</span>
    </div>
  )
}
