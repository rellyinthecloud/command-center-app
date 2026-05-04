export default function ToolDescription({ description }: { description: string }) {
  if (!description) return null
  return <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '12px' }}>{description}</span>
}
