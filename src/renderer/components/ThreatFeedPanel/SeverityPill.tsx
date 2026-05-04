import { SEVERITY_COLORS, type Severity } from '../../types'
import { SEV_LABEL } from './constants'

export default function SeverityPill({ severity, acknowledged }: { severity: Severity; acknowledged: boolean }) {
  const color = SEVERITY_COLORS[severity]
  return (
    <span className="font-bold mono"
      style={{ border: '1px solid', color, borderColor: color, padding: '2px 7px', borderRadius: 2, fontSize: '15px', letterSpacing: '0.06em', opacity: acknowledged ? 0.5 : 1 }}>
      {SEV_LABEL[severity]}
    </span>
  )
}
