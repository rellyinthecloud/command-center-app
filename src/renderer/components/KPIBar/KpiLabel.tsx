export default function KpiLabel({ text }: { text: string }) {
  return <span className="mono uppercase" style={{ color: 'var(--text-dim)', fontSize: '10px', letterSpacing: '0.08em' }}>{text}</span>
}
