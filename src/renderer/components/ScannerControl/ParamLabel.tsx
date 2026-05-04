export default function ParamLabel({ text }: { text: string }) {
  return <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '13px' }}>{text}</span>
}
