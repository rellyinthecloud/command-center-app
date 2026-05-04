export default function StepNumber({ index }: { index: number }) {
  return (
    <span className="mono flex-shrink-0 font-bold" style={{ color: 'var(--text-dim)', fontSize: '10px', minWidth: '14px', letterSpacing: '0.05em' }}>
      {String(index + 1).padStart(2, '0')}
    </span>
  )
}
