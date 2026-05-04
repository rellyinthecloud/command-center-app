export default function CriticalRing({ color }: { color: string }) {
  return <div className="absolute inset-[-4px] rounded-full animate-pulse-ring" style={{ border: `1px solid ${color}` }} />
}
