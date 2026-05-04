export default function PromptPreview({ prompt }: { prompt: string }) {
  if (!prompt) return null
  return (
    <div className="mono px-2.5 py-2 rounded overflow-x-auto"
      style={{ background: 'var(--bg-base)', border: '1px solid var(--border)', borderLeft: '2px solid var(--accent)', color: 'var(--accent)', fontSize: '12px', opacity: 0.9 }}>
      {prompt}
    </div>
  )
}
