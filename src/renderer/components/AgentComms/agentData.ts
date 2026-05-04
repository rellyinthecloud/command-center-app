export const AGENT_COLORS: Record<string, string> = {
  operator:              'var(--accent)',
  system:                'var(--text-dim)',
  security_orchestrator: '#00ff9d',
  command_center:        '#00ff9d',
  squad_manager:         '#00ff9d',
  environment_manager:   '#00ff9d',
  tooling:               '#00ff9d',
  wireless_discovery:    '#7c6fef',
  fingerprinting:        '#7c6fef',
  offensive_scan_detector:'#7c6fef',
  traffic_analysis:      '#7c6fef',
  security_forensics:    '#ffa726',
  vuln_assessment:       '#ffa726',
  data_viz:              '#ffa726',
  neutralization:        '#00c853',
  offensive_orchestrator:'#f44336',
  ble_attacker:          '#f44336',
  wifi_attacker:         '#f44336',
  iot_exploiter:         '#f44336',
}

export const AGENT_SHORT: Record<string, string> = {
  operator:               'you',
  system:                 '──',
  security_orchestrator:  'orch',
  command_center:         'cc',
  squad_manager:          'squad',
  environment_manager:    'env',
  tooling:                'tools',
  wireless_discovery:     'disc',
  fingerprinting:         'fp',
  offensive_scan_detector:'osd',
  traffic_analysis:       'traf',
  security_forensics:     'foren',
  vuln_assessment:        'vuln',
  data_viz:               'viz',
  neutralization:         'neut',
  offensive_orchestrator: 'red',
  ble_attacker:           'ble',
  wifi_attacker:          'wifi',
  iot_exploiter:          'iot',
}

export function agentColor(id: string) {
  return AGENT_COLORS[id] ?? 'var(--text-secondary)'
}

export function agentShort(id: string) {
  return AGENT_SHORT[id] ?? id.slice(0, 6)
}

export function fmtTime(ts: number) {
  return new Date(ts).toTimeString().slice(0, 8)
}
