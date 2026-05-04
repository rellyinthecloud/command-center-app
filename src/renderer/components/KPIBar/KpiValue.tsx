export default function KpiValue({ text, color }: { text: string | number; color: string }) {
  return <span className="mono font-bold" style={{ color, fontSize: '13px' }}>{text}</span>
}
