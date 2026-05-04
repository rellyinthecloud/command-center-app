import { AnimatePresence, motion } from 'framer-motion'
import { Info, CheckCircle, AlertTriangle, XCircle, X } from 'lucide-react'
import { useToastStore } from './toastStore'

const TYPE_CONFIG = {
  info:    { icon: Info,        color: 'var(--accent)',      bg: 'rgba(0,255,157,0.1)',   border: 'rgba(0,255,157,0.3)' },
  success: { icon: CheckCircle, color: 'var(--risk-low)',    bg: 'rgba(76,175,80,0.12)',  border: 'rgba(76,175,80,0.35)' },
  warning: { icon: AlertTriangle, color: 'var(--risk-medium)', bg: 'rgba(255,152,0,0.12)',  border: 'rgba(255,152,0,0.35)' },
  error:   { icon: XCircle,     color: 'var(--risk-critical)', bg: 'rgba(255,23,68,0.12)',  border: 'rgba(255,23,68,0.35)' },
}

export default function ToastStack() {
  const { toasts, removeToast } = useToastStore()

  return (
    <div className="fixed z-[200] flex flex-col gap-2 pointer-events-none"
      style={{ top: 16, right: 16, width: 340 }}
    >
      <AnimatePresence mode="popLayout">
        {toasts.map((toast) => {
          const config = TYPE_CONFIG[toast.type]
          const Icon = config.icon
          return (
            <motion.div
              key={toast.id}
              layout
              initial={{ opacity: 0, x: 40, scale: 0.95 }}
              animate={{ opacity: 1, x: 0, scale: 1 }}
              exit={{ opacity: 0, x: 40, scale: 0.95 }}
              transition={{ type: 'spring', stiffness: 400, damping: 32 }}
              className="pointer-events-auto hud-panel flex items-start gap-3 px-4 py-3"
              style={{
                background: config.bg,
                borderColor: config.border,
                boxShadow: `0 4px 24px rgba(0,0,0,0.5), 0 0 12px ${config.border}`,
              }}
            >
              <Icon size={16} style={{ color: config.color, flexShrink: 0, marginTop: 2 }} />
              <span className="flex-1" style={{ color: 'var(--text-primary)', fontSize: '15px', lineHeight: 1.5 }}>
                {toast.message}
              </span>
              <button
                onClick={() => removeToast(toast.id)}
                className="hover:opacity-80 transition-opacity flex-shrink-0"
                style={{ color: 'var(--text-dim)', marginTop: 2 }}
              >
                <X size={12} />
              </button>
            </motion.div>
          )
        })}
      </AnimatePresence>
    </div>
  )
}
