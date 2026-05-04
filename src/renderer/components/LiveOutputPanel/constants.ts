export const AGENT_OPTIONS = [
  { id: 'security_orchestrator',   label: 'Orchestrator',    group: 'Core' },
  { id: 'command_center',          label: 'Command Center',  group: 'Core' },
  { id: 'environment_manager',     label: 'Env Manager',     group: 'Core' },
  { id: 'tooling',                 label: 'Tooling',         group: 'Core' },
  { id: 'squad_manager',           label: 'Squad Mgr',       group: 'Core' },
  { id: 'wireless_discovery',      label: 'Discovery',       group: 'Recon' },
  { id: 'offensive_scan_detector', label: 'Scan Detector',   group: 'Recon' },
  { id: 'fingerprinting',          label: 'Fingerprinting',  group: 'Recon' },
  { id: 'traffic_analysis',        label: 'Traffic',         group: 'Recon' },
  { id: 'security_forensics',      label: 'Forensics',       group: 'Analysis' },
  { id: 'vuln_assessment',         label: 'Vuln Assess',     group: 'Analysis' },
  { id: 'neutralization',          label: 'Neutralization',  group: 'Defense' },
  { id: 'offensive_orchestrator',  label: 'Red Team Orch',   group: 'Offensive' },
  { id: 'ble_attacker',            label: 'BLE Attacker',    group: 'Offensive' },
  { id: 'wifi_attacker',           label: 'WiFi Attacker',   group: 'Offensive' },
  { id: 'iot_exploiter',           label: 'IoT Exploiter',   group: 'Offensive' },
]

export const GROUPS = ['Core', 'Recon', 'Analysis', 'Defense', 'Offensive']
