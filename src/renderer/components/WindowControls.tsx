import { X, Minus, Square } from 'lucide-react'

declare global {
  interface Window {
    electronAPI?: {
      minimize: () => void
      maximize: () => void
      close: () => void
    }
  }
}

export default function WindowControls() {
  const api = window.electronAPI

  return (
    <div className="flex items-center gap-1">
      <button
        onClick={() => api?.minimize()}
        className="w-7 h-7 flex items-center justify-center rounded hover:bg-white/10 transition-colors text-[var(--text-dim)] hover:text-[var(--text-secondary)]"
        aria-label="Minimize"
      >
        <Minus size={12} />
      </button>
      <button
        onClick={() => api?.maximize()}
        className="w-7 h-7 flex items-center justify-center rounded hover:bg-white/10 transition-colors text-[var(--text-dim)] hover:text-[var(--text-secondary)]"
        aria-label="Maximize"
      >
        <Square size={11} />
      </button>
      <button
        onClick={() => api?.close()}
        className="w-7 h-7 flex items-center justify-center rounded hover:bg-red-900/50 transition-colors text-[var(--text-dim)] hover:text-red-400"
        aria-label="Close"
      >
        <X size={13} />
      </button>
    </div>
  )
}
