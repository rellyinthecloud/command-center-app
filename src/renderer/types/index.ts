export type AgentStatus = 'healthy' | 'configured' | 'unreachable' | 'error'
export type ScanType = 'wifi' | 'ble' | 'all' | 'airodump' | 'nmap' | 'bettercap' | 'tshark' | 'monitor_on' | 'monitor_off'
export type ScanStatusState = 'running' | 'complete' | 'error'
export type Severity = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'
export type Protocol = 'wifi' | 'ble' | 'ethernet'
export type RiskLevel = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL' | 'UNKNOWN'
export type LogLevel = 'info' | 'warning' | 'error' | 'debug'

export interface AgentInfo {
  agent_id: string
  name: string
  port: number
  model: string
  status: AgentStatus
  last_checked: string
  running: boolean
}

export interface SystemStatus {
  cpu_percent: number
  memory_used_gb: number
  memory_total_gb: number
  disk_used_gb: number
  disk_total_gb: number
  uptime_secs: number
  agents_healthy: number
  agents_total: number
  threat_count: number
  device_count: number
  timestamp: string
}

export interface ThreatEvent {
  id: number
  timestamp: string
  agent_id: string
  severity: Severity
  description: string
  target: string
  action_taken: string
  acknowledged: boolean
}

export interface DeviceRecord {
  mac: string
  name: string
  protocol: Protocol
  rssi: number
  risk_level: RiskLevel
  first_seen: string
  last_seen: string
  lat: number
  lng: number
  tags: string[]
  trusted: boolean
}

export interface ScanLogLine {
  id: number
  timestamp: string
  agent_id: string
  message: string
  level: LogLevel
}

export interface RunRequest {
  agent_id: string
  prompt: string
}

export interface NetworkInterface {
  name: string
  up: boolean
  wireless: boolean
}

export interface ScanRecord {
  scan_id: string
  type: ScanType
  agent_id: string
  interface: string
  started_at: string
  status: ScanStatusState
}

export interface ScanStatusResponse {
  scans: ScanRecord[]
  running_count: number
  scan_types: string[]
}

export interface ScanRequest {
  type: ScanType
  interface?: string
  duration?: number
  target?: string
  nmap_profile?: string
  bettercap_preset?: string
  capture_filter?: string
}

export type ScanParam = 'interface' | 'duration' | 'target' | 'nmap_profile' | 'bettercap_preset' | 'capture_filter'

export interface ScanTypeDef {
  type: string
  agent_id: string
  params: ScanParam[]
  needs_monitor: boolean
  prompt_template: string
}

export interface ScanTypesResponse {
  types: ScanTypeDef[]
}

// ── Chain Types ───────────────────────────────────────────────

export type ChainStepStatus = 'pending' | 'running' | 'success' | 'failed' | 'skipped' | 'escalated' | 'dispatched'
export type ChainStatus = 'pending' | 'running' | 'success' | 'failed' | 'partial' | 'complete'
export type ChainFailureAction = 'escalate' | 'stop' | 'skip'

export interface ChainStep {
  agent_id: string
  tool: string
  params: Record<string, string>
  prompt: string
  on_failure: ChainFailureAction
}

export interface ChainRequest {
  steps: ChainStep[]
  name?: string
}

export interface ChainStepResult {
  step_index: number
  agent_id: string
  tool: string
  prompt: string
  status: ChainStepStatus
  output: string
  error?: string
}

export interface ChainResponse {
  chain_id: string
  name: string
  status: ChainStatus
  steps: ChainStepResult[]
  executed_at: string
}

// ── Agent Registry Types ───────────────────────────────────────

export interface AgentRegistryEntry {
  agent_id: string
  name: string
  port: number
  group: string
  color: string
  tool_count: number
  status: AgentStatus
  running: boolean
}

export interface AgentRegistryResponse {
  agents: AgentRegistryEntry[]
  total: number
  groups: string[]
}

export type SSEEventType =
  | 'agent_status'
  | 'threat'
  | 'device'
  | 'log'
  | 'system_status'
  | 'run_output'
  | 'chain_status'
  | 'chain_step'
  | 'keepalive'

export interface SSEEvent<T = unknown> {
  event: SSEEventType
  data: T
}

// ── Settings Types ────────────────────────────────────────────

export interface AppSettings {
  general: {
    theme: 'dark' | 'light'
    autoRefreshInterval: number
    maxLogLines: number
  }
  notifications: {
    enableToasts: boolean
    enableSoundAlerts: boolean
    toastTypes: {
      info: boolean
      warning: boolean
      error: boolean
      critical: boolean
    }
  }
  network: {
    eventBridgeUrl: string
    connectionTimeout: number
  }
  display: {
    fontSizeScale: number
    scanlineEnabled: boolean
    hudCornerAccents: boolean
  }
  shortcuts: Record<string, string>
}

export const DEFAULT_SETTINGS: AppSettings = {
  general: {
    theme: 'dark',
    autoRefreshInterval: 5000,
    maxLogLines: 500,
  },
  notifications: {
    enableToasts: true,
    enableSoundAlerts: true,
    toastTypes: {
      info: true,
      warning: true,
      error: true,
      critical: true,
    },
  },
  network: {
    eventBridgeUrl: 'http://localhost:8002',
    connectionTimeout: 5000,
  },
  display: {
    fontSizeScale: 1,
    scanlineEnabled: true,
    hudCornerAccents: true,
  },
  shortcuts: {
    '1': 'Mission Control',
    '2': 'Network Topology',
    '3': 'Proximity Heatmap',
    '4': 'Mission Timeline',
    '5': 'Forensics',
    '6': 'Settings',
    'Escape': 'Close drawer / modal',
    'Ctrl+Enter': 'Send command',
  },
}

// Severity ordering for filtering
export const SEVERITY_RANK: Record<Severity, number> = {
  LOW: 0,
  MEDIUM: 1,
  HIGH: 2,
  CRITICAL: 3,
}

export const RISK_COLORS: Record<RiskLevel, string> = {
  UNKNOWN: '#4a5568',
  LOW: '#00c853',
  MEDIUM: '#ff9800',
  HIGH: '#f44336',
  CRITICAL: '#ff1744',
}

export const SEVERITY_COLORS: Record<Severity, string> = {
  LOW: '#00c853',
  MEDIUM: '#ff9800',
  HIGH: '#f44336',
  CRITICAL: '#ff1744',
}
