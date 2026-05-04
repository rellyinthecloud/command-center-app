export default function PromptPreview({ prompt }: { prompt: string }) {
  return (
    <div className="mono px-2 py-1 rounded overflow-x-auto" style={{ background: 'var(--bg-base)', color: 'var(--text-secondary)', fontSize: '11px' }}>
      {prompt}
    </div>
  )
}
