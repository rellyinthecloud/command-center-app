import { Component, type ReactNode } from 'react'
import { motion } from 'framer-motion'
import { AlertTriangle, RotateCcw } from 'lucide-react'

interface Props {
  children: ReactNode
  fallback?: ReactNode
}

interface State {
  hasError: boolean
  error: Error | null
}

export class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    console.error('[WISMAS ErrorBoundary]', error, info)
  }

  handleReset = () => {
    this.setState({ hasError: false, error: null })
  }

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) return this.props.fallback
      return <ErrorFallback error={this.state.error} onReset={this.handleReset} />
    }
    return this.props.children
  }
}

function ErrorFallback({ error, onReset }: { error: Error | null; onReset: () => void }) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="flex flex-col items-center justify-center h-full gap-6 p-8"
    >
      <div className="hud-panel flex flex-col items-center gap-5 px-10 py-8 max-w-md text-center">
        <div className="relative">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 10, repeat: Infinity, ease: 'linear' }}
            className="absolute inset-[-12px] rounded-full border-2 border-dashed"
            style={{ borderColor: 'var(--risk-high)' }}
          />
          <AlertTriangle size={40} style={{ color: 'var(--risk-high)' }} />
        </div>

        <div className="flex flex-col gap-2">
          <h3
            className="font-bold tracking-widest uppercase"
            style={{ color: 'var(--risk-high)', fontSize: '22px' }}
          >
            System Fault
          </h3>
          <p style={{ color: 'var(--text-secondary)' }}>
            A component encountered an unexpected error.
          </p>
          {error && (
            <pre
              className="mono text-left px-4 py-3 rounded mt-2 overflow-auto max-h-32"
              style={{
                background: 'var(--bg-elevated)',
                color: 'var(--risk-high)',
                fontSize: '14px',
                border: '1px solid var(--border)',
              }}
            >
              {error.message}
            </pre>
          )}
        </div>

        <motion.button
          whileHover={{ scale: 1.04 }}
          whileTap={{ scale: 0.97 }}
          onClick={onReset}
          className="flex items-center gap-2 px-6 py-3 rounded font-bold tracking-wider uppercase"
          style={{
            background: 'var(--accent-muted)',
            color: 'var(--accent)',
            border: '1px solid var(--border-bright)',
            fontSize: '17px',
          }}
        >
          <RotateCcw size={14} />
          Recover
        </motion.button>
      </div>
    </motion.div>
  )
}
