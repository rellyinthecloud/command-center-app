import { motion, AnimatePresence } from 'framer-motion'
import { useEffect } from 'react'
import { X, CheckCircle, AlertTriangle, Info, AlertCircle } from 'lucide-react'

export type ToastType = 'success' | 'error' | 'warning' | 'info'

export interface Toast {
  id: string
  type: ToastType
  title: string
  message?: string
  duration?: number
  persistent?: boolean
}

const ICONS: Record<ToastType, React.ReactNode> = {
  success: <CheckCircle size={16} />,
  error: <AlertCircle size={16} />,
  warning: <AlertTriangle size={16} />,
  info: <Info size={16} />,
}

const COLORS: Record<ToastType, string> = {
  success: 'var(--risk-low)',
  error: 'var(--risk-high)',
  warning: 'var(--risk-medium)',
  info: 'var(--accent)',
}

interface ToastContainerProps {
  toasts: Toast[]
  onDismiss: (id: string) => void
}

export default function ToastContainer({ toasts, onDismiss }: ToastContainerProps) {
  return (
    <div className="fixed top-4 right-4 z-[100] flex flex-col gap-2 w-80">
      <AnimatePresence>
        {toasts.map((toast) => (
          <ToastItem key={toast.id} toast={toast} onDismiss={() => onDismiss(toast.id)} />
        ))}
      </AnimatePresence>
    </div>
  )
}

function ToastItem({ toast, onDismiss }: { toast: Toast; onDismiss: () => void }) {
  useEffect(() => {
    if (toast.persistent) return
    const timer = setTimeout(onDismiss, toast.duration ?? 4000)
    return () => clearTimeout(timer)
  }, [toast.persistent, toast.duration, onDismiss])

  return (
    <motion.div
      layout
      initial={{ opacity: 0, x: 40, scale: 0.95 }}
      animate={{ opacity: 1, x: 0, scale: 1 }}
      exit={{ opacity: 0, x: 40, scale: 0.95 }}
      transition={{ type: 'spring', stiffness: 400, damping: 30 }}
      className="hud-panel flex items-start gap-3 px-4 py-3"
      style={{
        borderLeft: `3px solid ${COLORS[toast.type]}`,
        boxShadow: `0 0 20px ${COLORS[toast.type]}11`,
      }}
    >
      <span style={{ color: COLORS[toast.type], flexShrink: 0, marginTop: 2 }}>{ICONS[toast.type]}</span>
      <div className="flex flex-col gap-0.5 flex-1 min-w-0">
        <span className="font-semibold" style={{ color: 'var(--text-primary)', fontSize: '15px' }}>
          {toast.title}
        </span>
        {toast.message && (
          <span className="mono" style={{ color: 'var(--text-secondary)', fontSize: '14px' }}>
            {toast.message}
          </span>
        )}
      </div>
      <button
        onClick={onDismiss}
        className="hover:opacity-100 transition-opacity p-0.5"
        style={{ color: 'var(--text-dim)' }}
      >
        <X size={14} />
      </button>
    </motion.div>
  )
}
