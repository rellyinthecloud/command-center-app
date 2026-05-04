import { create } from 'zustand'

export type CommRole = 'user' | 'agent' | 'system'

export interface CommMessage {
  id: string
  ts: number
  role: CommRole
  agent_id: string       // 'operator' for user, 'system' for events
  content: string
  streaming: boolean
  error: boolean
}

interface CommsState {
  messages: CommMessage[]
  activeStreamId: string | null

  addMessage: (msg: Omit<CommMessage, 'id'>) => string
  appendToStream: (chunk: string) => void
  endStream: (error?: boolean) => void
  clearMessages: () => void
}

let _msgCounter = 0

export const useCommsStore = create<CommsState>()((set, get) => ({
  messages: [],
  activeStreamId: null,

  addMessage: (msg) => {
    const id = `msg-${Date.now()}-${++_msgCounter}`
    set((s) => ({
      messages: [...s.messages, { ...msg, id }].slice(-2000),
      // If this is a streaming agent message, track its id
      activeStreamId: msg.streaming ? id : s.activeStreamId,
    }))
    return id
  },

  appendToStream: (chunk) => {
    const { activeStreamId } = get()
    if (!activeStreamId) return
    set((s) => ({
      messages: s.messages.map((m) =>
        m.id === activeStreamId ? { ...m, content: m.content + chunk } : m,
      ),
    }))
  },

  endStream: (error = false) => {
    const { activeStreamId } = get()
    if (!activeStreamId) return
    set((s) => ({
      messages: s.messages.map((m) =>
        m.id === activeStreamId ? { ...m, streaming: false, error } : m,
      ),
      activeStreamId: null,
    }))
  },

  clearMessages: () => set({ messages: [], activeStreamId: null }),
}))
