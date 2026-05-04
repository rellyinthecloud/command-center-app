import { useEffect, useRef, useState } from 'react'

export default function ScanlineOverlay() {
  const [enabled, setEnabled] = useState(true)

  useEffect(() => {
    // Listen for settings change
    const handler = () => {
      try {
        const raw = localStorage.getItem('wismas-app-state')
        if (!raw) return
        const state = JSON.parse(raw)
        setEnabled(state.state?.settings?.scanlinesEnabled ?? true)
      } catch {}
    }
    window.addEventListener('storage', handler)
    // Initial read
    handler()
    return () => window.removeEventListener('storage', handler)
  }, [])

  if (!enabled) return null

  return (
    <div
      className="fixed inset-0 pointer-events-none z-[9998]"
      style={{
        background: 'repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,0.04) 2px, rgba(0,0,0,0.04) 4px)',
      }}
    />
  )
}
