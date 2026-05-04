import type { ScanRecord } from '../../types'
import ScanPulse from './ScanPulse'
import ScanTypeBadge from './ScanTypeBadge'
import ScanOverflowBadge from './ScanOverflowBadge'

export default function ScanIndicator({ scans }: { scans: ScanRecord[] }) {
  const visible = scans.slice(0, 3)
  const overflow = scans.length - visible.length
  return (
    <div className="flex items-center gap-2 px-3">
      <ScanPulse />
      {visible.map((s) => <ScanTypeBadge key={s.scan_id} type={s.type} />)}
      <ScanOverflowBadge count={overflow} />
    </div>
  )
}
