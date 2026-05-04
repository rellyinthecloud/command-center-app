import KpiLabel from './KpiLabel'
import KpiValue from './KpiValue'
import FillBar from './FillBar'

interface FillChipProps { label: string; value: string; fill: number; alert?: boolean }

export default function FillChip({ label, value, fill, alert = false }: FillChipProps) {
  const color = alert ? 'var(--risk-high)' : 'var(--accent)'
  return (
    <div className="flex flex-col justify-center px-3" style={{ minWidth: '64px' }}>
      <div className="flex items-baseline gap-1.5">
        <KpiLabel text={label} />
        <KpiValue text={value} color={color} />
      </div>
      <FillBar fill={fill} alert={alert} />
    </div>
  )
}
