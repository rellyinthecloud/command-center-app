import KpiLabel from './KpiLabel'
import KpiValue from './KpiValue'

interface StatChipProps { label: string; value: string | number; color?: string }

export default function StatChip({ label, value, color = 'var(--text-secondary)' }: StatChipProps) {
  return (
    <div className="flex items-baseline gap-1.5 px-3">
      <KpiLabel text={label} />
      <KpiValue text={value} color={color} />
    </div>
  )
}
