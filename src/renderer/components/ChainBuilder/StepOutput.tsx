export default function StepOutput({ output }: { output: string }) {
  return (
    <div className="mono px-2 py-1 rounded whitespace-pre-wrap break-words max-h-20 overflow-y-auto"
      style={{ background: 'var(--bg-base)', color: 'var(--risk-low)', fontSize: '12px', opacity: 0.9 }}>
      {output.slice(0, 500)}
    </div>
  )
}
