import { useState, useEffect } from 'react'

export default function MissionClock() {
  const [tick, setTick] = useState(Date.now())
  useEffect(() => {
    const id = setInterval(() => setTick(Date.now()), 1000)
    return () => clearInterval(id)
  }, [])
  const t = new Date(tick)
  const hms = t.toTimeString().slice(0, 8)
  const date = t.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  return (
    <div className="flex items-baseline gap-1.5 px-4">
      <span className="mono" style={{ color: 'var(--text-dim)', fontSize: '10px', letterSpacing: '0.06em' }}>{date}</span>
      <span className="mono font-bold" style={{ color: 'var(--accent)', fontSize: '13px', letterSpacing: '0.06em', textShadow: '0 0 8px rgba(0,255,157,0.3)' }}>
        {hms}
      </span>
    </div>
  )
}
