import type { Protocol } from '../../types'
import { FILTER_TABS } from './constants'

export default function ProtocolTabs({ active, onChange }: { active: Protocol | 'all'; onChange: (p: Protocol | 'all') => void }) {
  return (
    <div className="flex border-b flex-shrink-0" style={{ borderColor: 'var(--border)' }}>
      {FILTER_TABS.map((tab) => (
        <button key={tab.id} onClick={() => onChange(tab.id)}
          className="flex-1 py-2.5 font-semibold tracking-wider uppercase transition-colors"
          style={{ color: active === tab.id ? 'var(--accent)' : 'var(--text-dim)', borderBottom: active === tab.id ? '2px solid var(--accent)' : '2px solid transparent', fontSize: '15px' }}>
          {tab.label}
        </button>
      ))}
    </div>
  )
}
