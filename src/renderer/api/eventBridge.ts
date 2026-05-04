import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef, useCallback } from 'react'
import type {
  AgentInfo,
  SystemStatus,
  ThreatEvent,
  DeviceRecord,
  ScanLogLine,
  RunRequest,
  NetworkInterface,
  ScanRequest,
  ScanStatusResponse,
  ScanTypesResponse,
  ChainRequest,
  ChainResponse,
  AgentRegistryResponse,
} from '../types'
import { useAppStore } from '../store/useAppStore'
import { useCommsStore } from '../store/useCommsStore'
import { toast } from '../components/toasts/toastStore'

const BASE = 'http://localhost:8002'

async function apiFetch<T>(path: string, opts?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, opts)
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res.json() as Promise<T>
}

// ── Queries ──────────────────────────────────────────────────────────────────

export function useAgents() {
  return useQuery<AgentInfo[]>({
    queryKey: ['agents'],
    queryFn: () => apiFetch('/agents'),
    refetchInterval: 5_000,
    staleTime: 3_000,
  })
}

export function useSystemStatus() {
  return useQuery<SystemStatus>({
    queryKey: ['status'],
    queryFn: () => apiFetch('/status'),
    refetchInterval: 3_000,
    staleTime: 2_000,
  })
}

export function useThreats(limit = 50, minSeverity?: string, includeAcked = false) {
  const params = new URLSearchParams({ limit: String(limit) })
  if (minSeverity) params.set('min_severity', minSeverity)
  if (includeAcked) params.set('include_acked', 'true')
  return useQuery<ThreatEvent[]>({
    queryKey: ['threats', limit, minSeverity, includeAcked],
    queryFn: () => apiFetch(`/threats?${params}`),
    refetchInterval: 4_000,
    staleTime: 2_000,
  })
}

export function useDevices(protocol?: string) {
  const params = protocol ? `?protocol=${protocol}` : ''
  return useQuery<DeviceRecord[]>({
    queryKey: ['devices', protocol],
    queryFn: () => apiFetch(`/devices${params}`),
    refetchInterval: 5_000,
    staleTime: 3_000,
  })
}

export function useLogs(limit = 100) {
  return useQuery<ScanLogLine[]>({
    queryKey: ['logs', limit],
    queryFn: () => apiFetch(`/logs?limit=${limit}`),
    refetchInterval: 2_000,
    staleTime: 1_000,
  })
}

// ── Mutations ─────────────────────────────────────────────────────────────────

export function useRunCommand() {
  const appendOutput = useAppStore((s) => s.appendLiveOutput)
  const { addMessage } = useCommsStore.getState()
  return useMutation({
    mutationFn: async (req: RunRequest) => {
      // User message into comms
      addMessage({ ts: Date.now(), role: 'user', agent_id: 'operator', content: req.prompt, streaming: false, error: false })
      // Open streaming agent slot
      addMessage({ ts: Date.now(), role: 'agent', agent_id: req.agent_id, content: '', streaming: true, error: false })
      appendOutput(`\n▶ [${req.agent_id}] ${req.prompt}`)
      const res = await fetch(`${BASE}/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(req),
      })
      if (!res.ok) {
        const err = await res.text()
        appendOutput(`[ERROR ${res.status}] ${err}`)
        useCommsStore.getState().endStream(true)
        throw new Error(`${res.status}`)
      }
      // Output arrives via SSE run_output / run_end events
    },
  })
}

export function useStartAgent() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (agent_id: string) =>
      apiFetch<{ agent_id: string; status: string; message: string; running: boolean }>(
        `/agents/${encodeURIComponent(agent_id)}/start`,
        { method: 'POST' },
      ),
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: ['agents'] })
      qc.invalidateQueries({ queryKey: ['agent-registry'] })
      toast(
        data.status === 'ok' ? data.message || 'Agent started' : `Start failed: ${data.message}`,
        data.status === 'ok' ? 'success' : 'error',
      )
    },
    onError: (err) => toast(`Failed to start agent: ${err.message}`, 'error'),
  })
}

export function useStopAgent() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (agent_id: string) =>
      apiFetch<{ agent_id: string; status: string; message: string; running: boolean }>(
        `/agents/${encodeURIComponent(agent_id)}/stop`,
        { method: 'POST' },
      ),
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: ['agents'] })
      qc.invalidateQueries({ queryKey: ['agent-registry'] })
      toast(
        data.status === 'ok' ? data.message || 'Agent stopped' : `Stop failed: ${data.message}`,
        data.status === 'ok' ? 'warning' : 'error',
      )
    },
    onError: (err) => toast(`Failed to stop agent: ${err.message}`, 'error'),
  })
}

export function useIsolateDevice() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (mac: string) =>
      apiFetch<{ mac: string; status: string }>(`/device/${encodeURIComponent(mac)}/isolate`, {
        method: 'POST',
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['devices'] })
      toast('Isolation request sent', 'warning')
    },
    onError: (err) => toast(`Isolate failed: ${err.message}`, 'error'),
  })
}

export function useAckThreat() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: number) =>
      apiFetch<{ id: number; acknowledged: boolean }>(`/threats/${id}/ack`, { method: 'POST' }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['threats'] }),
    onError: (err) => toast(`Ack failed: ${err.message}`, 'error'),
  })
}

export function useClearThreats() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (ackedOnly: boolean) =>
      apiFetch<{ status: string; deleted: number }>(`/threats/clear?acked_only=${ackedOnly}`, { method: 'DELETE' }),
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: ['threats'] })
      toast(`Cleared ${data.deleted} threat${data.deleted !== 1 ? 's' : ''}`, 'warning')
    },
    onError: (err) => toast(`Clear failed: ${err.message}`, 'error'),
  })
}

export function useTrustDevice() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (mac: string) =>
      apiFetch<DeviceRecord>(`/device/${encodeURIComponent(mac)}/trust`, { method: 'PATCH' }),
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: ['devices'] })
      toast(
        data.trusted ? 'Device marked as trusted' : 'Device trust revoked',
        data.trusted ? 'success' : 'warning',
      )
    },
    onError: (err) => {
      toast(`Trust toggle failed: ${err.message}`, 'error')
    },
  })
}

export function useInterfaces() {
  return useQuery<{ interfaces: NetworkInterface[] }>({
    queryKey: ['interfaces'],
    queryFn: () => apiFetch('/interfaces'),
    refetchInterval: 15_000,
    staleTime: 10_000,
  })
}

export function useScanTypes() {
  return useQuery<ScanTypesResponse>({
    queryKey: ['scan-types'],
    queryFn: () => apiFetch('/scan/types'),
    staleTime: 60_000,
  })
}

export function useScanStatus() {
  return useQuery<ScanStatusResponse>({
    queryKey: ['scan-status'],
    queryFn: () => apiFetch('/scan/status'),
    refetchInterval: 2_000,
    staleTime: 1_000,
  })
}

export function useStartScan() {
  const qc = useQueryClient()
  const appendOutput = useAppStore((s) => s.appendLiveOutput)
  return useMutation({
    mutationFn: async (req: ScanRequest) => {
      const res = await fetch(`${BASE}/scan`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(req),
      })
      if (!res.ok) {
        const err = await res.text()
        throw new Error(`${res.status}: ${err}`)
      }
      return res.json() as Promise<{ scan_id: string; agent_id: string; status: string; type: string }>
    },
    onSuccess: (data) => {
      appendOutput(`\n▶ [SCAN:${data.type.toUpperCase()}] Started via ${data.agent_id} (id:${data.scan_id})`)
      qc.invalidateQueries({ queryKey: ['scan-status'] })
    },
    onError: (err) => toast(`Scan failed: ${err.message}`, 'error'),
  })
}

export function useFingerprintDevice() {
  const appendOutput = useAppStore((s) => s.appendLiveOutput)
  return useMutation({
    mutationFn: (mac: string) =>
      apiFetch<{ mac: string; status: string; agent_id: string }>(
        `/device/${encodeURIComponent(mac)}/fingerprint`,
        { method: 'POST' },
      ),
    onSuccess: (data) => {
      appendOutput(`\n▶ [FINGERPRINT] Analyzing ${data.mac}...`)
      toast(`Fingerprinting ${data.mac}`, 'info')
    },
    onError: (err) => toast(`Fingerprint failed: ${err.message}`, 'error'),
  })
}

export function useBlockDevice() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (mac: string) =>
      apiFetch<{ mac: string; status: string }>(`/device/${encodeURIComponent(mac)}/block`, { method: 'POST' }),
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: ['devices'] })
      toast(`Block requested for ${data.mac}`, 'warning')
    },
    onError: (err) => toast(`Block failed: ${err.message}`, 'error'),
  })
}

export function useDeauthDevice() {
  return useMutation({
    mutationFn: (mac: string) =>
      apiFetch<{ mac: string; status: string }>(`/device/${encodeURIComponent(mac)}/deauth`, { method: 'POST' }),
    onSuccess: (data) => toast(`Deauth sent to ${data.mac}`, 'warning'),
    onError: (err) => toast(`Deauth failed: ${err.message}`, 'error'),
  })
}

export function useAgentRegistry() {
  return useQuery<AgentRegistryResponse>({
    queryKey: ['agent-registry'],
    queryFn: () => apiFetch('/agents/registry'),
    refetchInterval: 10_000,
    staleTime: 8_000,
  })
}

export function useChains(limit = 20) {
  return useQuery<ChainResponse[]>({
    queryKey: ['chains', limit],
    queryFn: () => apiFetch(`/chains?limit=${limit}`),
    refetchInterval: 5_000,
    staleTime: 3_000,
  })
}

export function useRunChain() {
  const qc = useQueryClient()
  const appendOutput = useAppStore((s) => s.appendLiveOutput)
  return useMutation({
    mutationFn: async (req: ChainRequest) => {
      appendOutput(`\n▶ [CHAIN:${req.name ?? 'unnamed'}] Executing ${req.steps.length} steps...`)
      const res = await fetch(`${BASE}/chain`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(req),
      })
      if (!res.ok) {
        const err = await res.text()
        appendOutput(`[CHAIN ERROR ${res.status}] ${err}`)
        throw new Error(`${res.status}`)
      }
      return res.json() as Promise<ChainResponse>
    },
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: ['chains'] })
      appendOutput(`\n✓ [CHAIN:${data.chain_id.slice(0, 8)}] ${data.status.toUpperCase()} — ${data.steps.length} steps`)
    },
    onError: (err) => toast(`Chain failed: ${err.message}`, 'error'),
  })
}

// ── SSE connection ────────────────────────────────────────────────────────────

export function useSSE() {
  const qc = useQueryClient()
  const { appendLiveOutput, setSseConnected } = useAppStore()

  // Keep stable refs so the connect() closure never goes stale
  const qcRef = useRef(qc)
  const appendRef = useRef(appendLiveOutput)
  const connectedRef = useRef(setSseConnected)
  useEffect(() => { qcRef.current = qc }, [qc])
  useEffect(() => { appendRef.current = appendLiveOutput }, [appendLiveOutput])
  useEffect(() => { connectedRef.current = setSseConnected }, [setSseConnected])

  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const reconnectAttemptsRef = useRef(0)
  const esRef = useRef<EventSource | null>(null)

  const connect = useCallback(() => {
    if (esRef.current?.readyState === EventSource.OPEN) return

    const es = new EventSource(`${BASE}/events`)
    esRef.current = es

    es.onopen = () => {
      connectedRef.current(true)
      reconnectAttemptsRef.current = 0
      useCommsStore.getState().addMessage({
        ts: Date.now(), role: 'system', agent_id: 'system',
        content: 'bridge connected', streaming: false, error: false,
      })
    }

    es.onerror = () => {
      connectedRef.current(false)
      es.close()
      esRef.current = null
      const delay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current), 30000)
      reconnectAttemptsRef.current++
      reconnectTimeoutRef.current = setTimeout(connect, delay)
    }

    // Invalidate query caches on push events so React Query re-fetches fresh data
    es.addEventListener('threat', () => {
      qcRef.current.invalidateQueries({ queryKey: ['threats'] })
    })
    es.addEventListener('device', () => {
      qcRef.current.invalidateQueries({ queryKey: ['devices'] })
    })
    es.addEventListener('log', () => {
      qcRef.current.invalidateQueries({ queryKey: ['logs'] })
    })
    es.addEventListener('agent_status', () => {
      qcRef.current.invalidateQueries({ queryKey: ['agents'] })
      qcRef.current.invalidateQueries({ queryKey: ['agent-registry'] })
    })
    es.addEventListener('system_status', () => {
      qcRef.current.invalidateQueries({ queryKey: ['status'] })
    })
    es.addEventListener('scan_status', () => {
      qcRef.current.invalidateQueries({ queryKey: ['scan-status'] })
    })
    es.addEventListener('device_action', () => {
      qcRef.current.invalidateQueries({ queryKey: ['devices'] })
    })
    es.addEventListener('run_output', (ev: MessageEvent) => {
      try {
        const parsed = JSON.parse(ev.data) as { text: string }
        if (parsed.text) {
          appendRef.current(parsed.text)
          useCommsStore.getState().appendToStream(parsed.text)
        }
      } catch { /* malformed — ignore */ }
    })
    es.addEventListener('run_end', (ev: MessageEvent) => {
      try {
        const parsed = JSON.parse(ev.data) as { agent_id: string; status: string; message?: string }
        useCommsStore.getState().endStream(parsed.status !== 'ok')
      } catch { /* ignore */ }
    })
    es.addEventListener('chain_status', (ev: MessageEvent) => {
      try {
        const parsed = JSON.parse(ev.data) as { chain_id: string; status: string; message?: string }
        const text = `chain ${parsed.chain_id.slice(0, 8)} → ${parsed.status}${parsed.message ? ` — ${parsed.message}` : ''}`
        appendRef.current(`\n[CHAIN:${parsed.chain_id.slice(0, 8)}] ${parsed.status.toUpperCase()}${parsed.message ? ` — ${parsed.message}` : ''}`)
        useCommsStore.getState().addMessage({ ts: Date.now(), role: 'system', agent_id: 'system', content: text, streaming: false, error: false })
        qcRef.current.invalidateQueries({ queryKey: ['chains'] })
      } catch { /* ignore */ }
    })
    es.addEventListener('chain_step', (ev: MessageEvent) => {
      try {
        const parsed = JSON.parse(ev.data) as { step_index: number; agent_id: string; tool: string; status: string; error?: string }
        const icon = parsed.status === 'success' ? '✓' : parsed.status === 'failed' ? '✗' : parsed.status === 'escalated' ? '⬆' : '·'
        const text = `${icon} step ${parsed.step_index + 1} — ${parsed.agent_id}/${parsed.tool} → ${parsed.status}${parsed.error ? ` (${parsed.error})` : ''}`
        appendRef.current(`  ${icon} [${parsed.step_index + 1}] ${parsed.agent_id}/${parsed.tool} → ${parsed.status}${parsed.error ? ` (${parsed.error})` : ''}`)
        useCommsStore.getState().addMessage({ ts: Date.now(), role: 'system', agent_id: 'system', content: text, streaming: false, error: false })
      } catch { /* ignore */ }
    })
  }, []) // stable — all state accessed via refs

  useEffect(() => {
    connect()
    return () => {
      if (reconnectTimeoutRef.current) clearTimeout(reconnectTimeoutRef.current)
      esRef.current?.close()
      esRef.current = null
      connectedRef.current(false)
    }
  }, [connect])
}
