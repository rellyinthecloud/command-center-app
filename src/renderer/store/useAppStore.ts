import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type {
  AgentInfo,
  DeviceRecord,
  ThreatEvent,
  ScanLogLine,
  SystemStatus,
} from '../types'
import type { Toast } from '../components/ToastContainer'

export type ViewId = 'mission' | 'topology' | 'heatmap' | 'timeline' | 'forensics' | 'settings'

export interface AppSettings {
  // General
  autoRefreshInterval: number // seconds
  maxLogLines: number
  // Notifications
  notificationsEnabled: boolean
  soundAlertsEnabled: boolean
  toastDuration: number
  // Network
  eventBridgeUrl: string
  connectionTimeout: number
  // Display
  fontSizeScale: number
  scanlinesEnabled: boolean
  hudCornersEnabled: boolean
  // Shortcuts reference (read-only display)
  shortcutsVisible: boolean
}

const DEFAULT_SETTINGS: AppSettings = {
  autoRefreshInterval: 5,
  maxLogLines: 1000,
  notificationsEnabled: true,
  soundAlertsEnabled: false,
  toastDuration: 4000,
  eventBridgeUrl: 'http://localhost:8002',
  connectionTimeout: 30,
  fontSizeScale: 1,
  scanlinesEnabled: true,
  hudCornersEnabled: true,
  shortcutsVisible: false,
}

interface AppState {
  // Navigation
  activeView: ViewId
  viewHistory: ViewId[]
  setView: (v: ViewId) => void

  // Selected device (for detail drawer)
  selectedDevice: DeviceRecord | null
  setSelectedDevice: (d: DeviceRecord | null) => void

  // Panel collapse state (Mission Control)
  collapsedPanels: Set<string>
  togglePanel: (id: string) => void

  // SSE connection state
  sseConnected: boolean
  setSseConnected: (c: boolean) => void
  sseReconnectAttempts: number
  incrementReconnect: () => void
  resetReconnect: () => void

  // Live output
  liveOutput: string
  appendLiveOutput: (text: string) => void
  clearLiveOutput: () => void
  activeAgent: string
  setActiveAgent: (id: string) => void
  commandHistory: string[]
  addToHistory: (cmd: string) => void

  // Toast notifications
  toasts: Toast[]
  addToast: (toast: Omit<Toast, 'id'>) => void
  dismissToast: (id: string) => void
  clearToasts: () => void

  // Settings
  settings: AppSettings
  updateSettings: (patch: Partial<AppSettings>) => void
  resetSettings: () => void
}

export const useAppStore = create<AppState>()(
  persist(
    (set, get) => ({
      activeView: 'mission',
      viewHistory: ['mission'],
      setView: (v) =>
        set((s) => ({
          activeView: v,
          viewHistory: [...s.viewHistory, v].slice(-10),
        })),

      selectedDevice: null,
      setSelectedDevice: (d) => set({ selectedDevice: d }),

      collapsedPanels: new Set(),
      togglePanel: (id) =>
        set((s) => {
          const next = new Set(s.collapsedPanels)
          if (next.has(id)) next.delete(id)
          else next.add(id)
          return { collapsedPanels: next }
        }),

      sseConnected: false,
      setSseConnected: (c) => set({ sseConnected: c }),
      sseReconnectAttempts: 0,
      incrementReconnect: () => set((s) => ({ sseReconnectAttempts: s.sseReconnectAttempts + 1 })),
      resetReconnect: () => set({ sseReconnectAttempts: 0 }),

      liveOutput: '',
      appendLiveOutput: (text) =>
        set((s) => ({
          liveOutput: (s.liveOutput + '\n' + text).slice(-50000),
        })),
      clearLiveOutput: () => set({ liveOutput: '' }),
      activeAgent: 'security_orchestrator',
      setActiveAgent: (id) => set({ activeAgent: id }),
      commandHistory: [],
      addToHistory: (cmd) =>
        set((s) => ({
          commandHistory: [...s.commandHistory.filter((c) => c !== cmd), cmd].slice(-50),
        })),

      toasts: [],
      addToast: (toast) => {
        const id = `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`
        set((s) => ({ toasts: [toast as Toast, ...s.toasts].slice(0, 5) }))
        // Return the id for reference
        return id
      },
      dismissToast: (id) =>
        set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) })),
      clearToasts: () => set({ toasts: [] }),

      settings: DEFAULT_SETTINGS,
      updateSettings: (patch) =>
        set((s) => ({
          settings: { ...s.settings, ...patch },
        })),
      resetSettings: () => set({ settings: DEFAULT_SETTINGS }),
    }),
    {
      name: 'wismas-app-state',
      partialize: (state) => ({
        activeView: state.activeView,
        collapsedPanels: Array.from(state.collapsedPanels),
        activeAgent: state.activeAgent,
        commandHistory: state.commandHistory,
        settings: state.settings,
      }),
      merge: (persisted: any, current) => ({
        ...current,
        ...persisted,
        collapsedPanels: new Set(persisted.collapsedPanels ?? []),
      }),
    },
  ),
)
