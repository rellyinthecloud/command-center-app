/**
 * Export utilities for Tandemwork Command Center
 * Supports CSV and JSON downloads via browser Blob API.
 */

function downloadBlob(data: BlobPart, filename: string, type: string) {
  const blob = new Blob([data], { type })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

function escapeCSV(value: unknown): string {
  const s = String(value ?? '')
  if (s.includes(',') || s.includes('"') || s.includes('\n')) {
    return `"${s.replace(/"/g, '""')}"`
  }
  return s
}

function toCSV(rows: Record<string, unknown>[], headers?: string[]): string {
  if (rows.length === 0) return ''
  const cols = headers ?? Object.keys(rows[0])
  const lines = [
    cols.join(','),
    ...rows.map((row) => cols.map((c) => escapeCSV(row[c])).join(',')),
  ]
  return lines.join('\n')
}

// ── Device Export ────────────────────────────────────────────

export interface DeviceExportRow {
  mac: string
  name: string
  protocol: string
  rssi: number
  risk_level: string
  trusted: boolean
  first_seen: string
  last_seen: string
  tags: string
}

export function exportDevices(
  devices: { mac: string; name: string; protocol: string; rssi: number; risk_level: string; trusted: boolean; first_seen: string; last_seen: string; tags: string[] }[],
  format: 'csv' | 'json' = 'csv'
) {
  const rows: DeviceExportRow[] = devices.map((d) => ({
    ...d,
    tags: d.tags.join('; '),
  }))

  if (format === 'csv') {
    downloadBlob(toCSV(rows), `devices_${timestamp()}.csv`, 'text/csv')
  } else {
    downloadBlob(JSON.stringify(rows, null, 2), `devices_${timestamp()}.json`, 'application/json')
  }
}

// ── Threat Export ────────────────────────────────────────────

export interface ThreatExportRow {
  id: number
  timestamp: string
  agent_id: string
  severity: string
  description: string
  target: string
  action_taken: string
}

export function exportThreats(
  threats: ThreatExportRow[],
  format: 'csv' | 'json' = 'csv',
  dateRange?: { from: string; to: string }
) {
  let rows = threats
  if (dateRange) {
    const from = new Date(dateRange.from).getTime()
    const to = new Date(dateRange.to).getTime()
    rows = threats.filter((t) => {
      const ts = new Date(t.timestamp).getTime()
      return ts >= from && ts <= to
    })
  }

  if (format === 'csv') {
    downloadBlob(toCSV(rows), `threats_${timestamp()}.csv`, 'text/csv')
  } else {
    downloadBlob(JSON.stringify(rows, null, 2), `threats_${timestamp()}.json`, 'application/json')
  }
}

// ── Log Export ───────────────────────────────────────────────

export interface LogExportRow {
  id: number
  timestamp: string
  agent_id: string
  level: string
  message: string
}

export function exportLogs(
  logs: LogExportRow[],
  format: 'csv' | 'json' = 'csv'
) {
  if (format === 'csv') {
    downloadBlob(toCSV(logs), `logs_${timestamp()}.csv`, 'text/csv')
  } else {
    downloadBlob(JSON.stringify(logs, null, 2), `logs_${timestamp()}.json`, 'application/json')
  }
}

function timestamp(): string {
  const now = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}_${pad(now.getHours())}${pad(now.getMinutes())}`
}
