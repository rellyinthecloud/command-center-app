import type { RightPanel } from './constants'
import PanelTab from './PanelTab'

export default function PanelTabs({ active, chainCount, onChange }: { active: RightPanel; chainCount: number; onChange: (p: RightPanel) => void }) {
  return (
    <div className="flex border-b flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      <PanelTab id="form"  active={active === 'form'}  chainCount={chainCount} onClick={() => onChange('form')} />
      <PanelTab id="chain" active={active === 'chain'} chainCount={chainCount} onClick={() => onChange('chain')} />
    </div>
  )
}
