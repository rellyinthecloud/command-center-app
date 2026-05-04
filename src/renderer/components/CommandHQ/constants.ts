export const AGENT_GROUPS: { label: string; ids: string[] }[] = [
  { label: 'Core',      ids: ['security_orchestrator', 'command_center', 'squad_manager', 'environment_manager', 'tooling'] },
  { label: 'Recon',     ids: ['wireless_discovery', 'offensive_scan_detector', 'fingerprinting', 'traffic_analysis'] },
  { label: 'Analysis',  ids: ['security_forensics', 'vuln_assessment', 'data_viz'] },
  { label: 'Defense',   ids: ['neutralization'] },
  { label: 'Offensive', ids: ['offensive_orchestrator', 'ble_attacker', 'wifi_attacker', 'iot_exploiter'] },
]

export const AGENT_LABELS: Record<string, string> = {
  security_orchestrator:  'Orchestrator',  command_center: 'Cmd Center',
  environment_manager:    'Env Mgr',       tooling: 'Tooling',
  squad_manager:          'Squad Mgr',     wireless_discovery: 'Discovery',
  offensive_scan_detector:'Scan Detector', fingerprinting: 'Fingerprint',
  traffic_analysis:       'Traffic',       security_forensics: 'Forensics',
  vuln_assessment:        'Vuln Assess',   neutralization: 'Neutralize',
  offensive_orchestrator: 'Red Orch',      ble_attacker: 'BLE Atk',
  wifi_attacker:          'WiFi Atk',      iot_exploiter: 'IoT Exploit',
  data_viz:               'Data Intel',
}

export type RightPanel = 'form' | 'chain'
