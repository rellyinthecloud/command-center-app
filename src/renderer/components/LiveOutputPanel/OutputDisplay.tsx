export default function OutputDisplay({ output, endRef }: { output: string; endRef: React.RefObject<HTMLDivElement> }) {
  return (
    <div className="flex-1 overflow-y-auto px-5 py-4 mono" style={{ color: 'var(--accent)', background: 'var(--bg-base)', lineHeight: '1.7' }}>
      {output ? <pre className="whitespace-pre-wrap break-words">{output}</pre> : <span style={{ color: 'var(--text-dim)', fontSize: '15px' }}>Awaiting command...</span>}
      <div ref={endRef} />
    </div>
  )
}
