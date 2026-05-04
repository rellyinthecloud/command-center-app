import { AnimatePresence, motion } from 'framer-motion'
import { useEffect, useCallback } from 'react'
import { useAppStore, type ViewId } from './store/useAppStore'
import { useSSE } from './api/eventBridge'
import { useQueryClient } from '@tanstack/react-query'
import NavBar from './components/NavBar'
import ToastContainer from './components/ToastContainer'
import { ErrorBoundary } from './components/ErrorBoundary'
import MissionControl from './views/MissionControl'
import NetworkTopology from './views/NetworkTopology'
import ProximityHeatmap from './views/ProximityHeatmap'
import MissionTimeline from './views/MissionTimeline'
import Forensics from './views/Forensics'
import Settings from './views/Settings'

const VIEW_ORDER: ViewId[] = ['mission', 'topology', 'heatmap', 'timeline', 'forensics']

const VIEW_COMPONENTS: Record<ViewId, React.ComponentType> = {
  mission:   MissionControl,
  topology:  NetworkTopology,
  heatmap:   ProximityHeatmap,
  timeline:  MissionTimeline,
  forensics: Forensics,
  settings:  Settings,
}

const VIEW_VARIANTS: Record<ViewId, { enter: object; center: object; exit: object }> = {
  mission: {
    enter:  { opacity: 0, scale: 0.93, filter: 'blur(7px)' },
    center: { opacity: 1, scale: 1,    filter: 'blur(0px)' },
    exit:   { opacity: 0, scale: 0.97, filter: 'blur(3px)' },
  },
  topology: {
    enter:  { opacity: 0, x: '-7%', filter: 'blur(4px)' },
    center: { opacity: 1, x: 0,     filter: 'blur(0px)' },
    exit:   { opacity: 0, x: '5%',  filter: 'blur(2px)' },
  },
  heatmap: {
    enter:  { opacity: 0, scale: 1.07, rotate: 1.5 },
    center: { opacity: 1, scale: 1,    rotate: 0   },
    exit:   { opacity: 0, scale: 0.94, rotate: -1  },
  },
  timeline: {
    enter:  { opacity: 0, y: '5%'  },
    center: { opacity: 1, y: 0     },
    exit:   { opacity: 0, y: '-4%' },
  },
  forensics: {
    enter:  { opacity: 0, y: '-5%', filter: 'blur(8px)' },
    center: { opacity: 1, y: 0,     filter: 'blur(0px)' },
    exit:   { opacity: 0, y: '4%',  filter: 'blur(3px)' },
  },
  settings: {
    enter:  { opacity: 0, scale: 0.95, filter: 'blur(6px)' },
    center: { opacity: 1, scale: 1,    filter: 'blur(0px)' },
    exit:   { opacity: 0, scale: 0.98, filter: 'blur(2px)' },
  },
}

const VIEW_TRANSITIONS: Record<ViewId, object> = {
  mission:   { duration: 0.42, ease: [0.4, 0, 0.2, 1] },
  topology:  { type: 'spring', stiffness: 300, damping: 30, mass: 0.9 },
  heatmap:   { type: 'spring', stiffness: 190, damping: 22, mass: 1.1 },
  timeline:  { type: 'spring', stiffness: 360, damping: 36, mass: 0.7 },
  forensics: { duration: 0.48, ease: [0.22, 1, 0.36, 1] },
  settings:  { duration: 0.35, ease: [0.4, 0, 0.2, 1] },
}

export default function App() {
  const { activeView, setView, setSelectedDevice, clearLiveOutput, toasts, dismissToast } = useAppStore()
  const qc = useQueryClient()
  useSSE()

  const refreshData = useCallback(() => {
    qc.invalidateQueries()
  }, [qc])

  // Keyboard shortcuts
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      const isInput = e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement || e.target instanceof HTMLSelectElement
      const isMeta = e.metaKey || e.ctrlKey

      // Escape — close drawer
      if (e.key === 'Escape') {
        setSelectedDevice(null)
        return
      }

      // Ctrl/Cmd+K — focus command input
      if (isMeta && e.key === 'k' && !e.shiftKey) {
        e.preventDefault()
        const input = document.querySelector('[data-command-input="true"]') as HTMLInputElement | null
        input?.focus()
        return
      }

      // Ctrl/Cmd+Shift+K — clear output
      if (isMeta && e.shiftKey && e.key === 'K') {
        e.preventDefault()
        clearLiveOutput()
        return
      }

      // F5 or Ctrl/Cmd+R — refresh data (prevent browser reload)
      if (e.key === 'F5' || (isMeta && e.key === 'r')) {
        e.preventDefault()
        refreshData()
        return
      }

      // Number keys for view switching (only when not in an input)
      if (!isInput) {
        const idx = parseInt(e.key) - 1
        if (idx >= 0 && idx < VIEW_ORDER.length) {
          setView(VIEW_ORDER[idx])
        }
      }
    }

    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [setView, setSelectedDevice, clearLiveOutput, refreshData])

  const ActiveView = VIEW_COMPONENTS[activeView]
  const variants  = VIEW_VARIANTS[activeView]
  const transition = VIEW_TRANSITIONS[activeView]

  return (
    <div className="flex flex-col h-full" style={{ background: 'var(--bg-base)' }}>
      <NavBar />
      <ToastContainer toasts={toasts} onDismiss={dismissToast} />
      <main className="flex-1 overflow-hidden relative">
        <AnimatePresence mode="wait">
          <motion.div
            key={activeView}
            initial={variants.enter}
            animate={variants.center}
            exit={variants.exit}
            transition={transition}
            className="absolute inset-0"
          >
            <ErrorBoundary>
              <ActiveView />
            </ErrorBoundary>
          </motion.div>
        </AnimatePresence>
      </main>
    </div>
  )
}
