import type { Protocol } from '../../types'

export const FILTER_TABS: { id: Protocol | 'all'; label: string }[] = [
  { id: 'all', label: 'All' },
  { id: 'wifi', label: 'WiFi' },
  { id: 'ble', label: 'BLE' },
  { id: 'ethernet', label: 'ETH' },
]

export const RISK_RANK: Record<string, number> = {
  CRITICAL: 4, HIGH: 3, MEDIUM: 2, LOW: 1, UNKNOWN: 0,
}
