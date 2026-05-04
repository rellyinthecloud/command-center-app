import type { ScanTypeDef } from '../../types'

export const SCAN_UI: Record<string, { color: string }> = {
  wifi:        { color: 'var(--accent)' },
  ble:         { color: '#7c6fef' },
  all:         { color: 'var(--risk-medium)' },
  airodump:    { color: '#4fc3f7' },
  nmap:        { color: '#66bb6a' },
  bettercap:   { color: '#ffa726' },
  tshark:      { color: '#ef5350' },
  monitor_on:  { color: 'var(--risk-low)' },
  monitor_off: { color: 'var(--text-dim)' },
}

export const NMAP_PROFILES = ['quick', 'stealth', 'service', 'vuln', 'full', 'udp', 'iot']
export const BETTERCAP_PRESETS = ['net', 'arp', 'wifi', 'ble', 'recon']

export const inputStyle: React.CSSProperties = {
  background: 'var(--bg-elevated)',
  color: 'var(--text-primary)',
  borderColor: 'var(--border)',
  fontSize: '14px',
}
