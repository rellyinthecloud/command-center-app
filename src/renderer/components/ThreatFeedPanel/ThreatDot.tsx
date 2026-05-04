import { SEVERITY_COLORS, type Severity } from '../../types'
import CriticalRing from './CriticalRing'

export default function ThreatDot({ severity, acknowledged }: { severity: Severity; acknowledged: boolean }) {
  const color = SEVERITY_COLORS[severity]
  return (
    <div className="relative flex-shrink-0 mt-1.5">
      <div className="w-2 h-2 rounded-full" style={{ background: color }} />
      {severity === 'CRITICAL' && !acknowledged && <CriticalRing color={color} />}
    </div>
  )
}
