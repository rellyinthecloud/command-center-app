import { ChevronUp, ChevronDown } from 'lucide-react'

export default function StepNav({ index, total, onMove }: { index: number; total: number; onMove: (dir: -1 | 1) => void }) {
  return (
    <>
      <button onClick={() => onMove(-1)} disabled={index === 0} className="p-0.5 rounded hover:bg-white/10 disabled:opacity-20 flex-shrink-0" style={{ color: 'var(--text-dim)' }} aria-label="Move step up"><ChevronUp size={10} /></button>
      <button onClick={() => onMove(1)} disabled={index === total - 1} className="p-0.5 rounded hover:bg-white/10 disabled:opacity-20 flex-shrink-0" style={{ color: 'var(--text-dim)' }} aria-label="Move step down"><ChevronDown size={10} /></button>
    </>
  )
}
