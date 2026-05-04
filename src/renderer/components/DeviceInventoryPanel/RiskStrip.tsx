import { RISK_COLORS, type RiskLevel } from '../../types'

export default function RiskStrip({ riskLevel }: { riskLevel: RiskLevel }) {
  return <div className="w-1 h-10 rounded-full flex-shrink-0" style={{ background: RISK_COLORS[riskLevel] }} />
}
