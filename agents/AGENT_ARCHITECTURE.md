# Wireless IoT Security Multi-Agent System (WISMAS) Architecture

This document details the roles, toolsets, and communication architecture of the 15 distinct autonomous agents comprising the WISMAS platform.

---

## 🌐 Communication and Integration Architecture

The overarching design paradigm relies heavily on the **A2A (Agent-to-Agent) protocol** operating over a centralized FastAPI event bridge (`bridge/event_bridge.py`).

### Routes of Communication
1. **Agent-to-Agent (A2A)**: All agents act as A2A clients (or peers) communicating via defined A2A message schemas. This allows specialized agents to asynchronously request tasks from other agents (e.g., `orchestrator` requesting `discovery` to perform a scan).
2. **Event Bridge (Pub/Sub & SSE)**: The centralized FastAPI bridge aggregates the A2A traffic and system state. It exposes a Server-Sent Events (SSE) endpoint (`/events`) that the `command_center` (Electron UI) listens to for real-time visual updates (threats, device statuses, metrics).
3. **Squad Dynamics**: Agents can be grouped into temporary "Squads" managed by the `squad_manager` for multi-stage tasks (e.g., a "Red Team Squad" consisting of `offensive_orchestrator`, `ble_attacker`, and `wifi_attacker`).

### Human Control Integration
- **Ultimate Authority**: The human user possesses complete authority to override, pause, resume, or manually control any agent or squad.
- **Routing**: Human inputs via the Command Center UI are parsed by the `command_center` agent, broadcasted over the Event Bridge, and all running agents evaluate these inputs to immediately comply with override or halt commands.

---

## 🤖 Agent Roles & Toolsets

### Meta-Specialists & Orchestrators

#### 1. WirelessSecurityOrchestrator (`orchestrator`)
- **Role**: System Coordinator (A2A Client)
- **Description**: The main coordinator that manages the entire system, interprets high-level goals, dispatches squads, aggregates results, and ensures real-time operational flow.
- **Tools**: A2A Client, Squad Dispatch & Recall Tool, Human Override Handler.

#### 2. SquadManagerAgent (`squad_manager`)
- **Role**: Specialist
- **Description**: Dynamically manages the creation, dispatch, monitoring, and recall of agent squads for different complex missions.
- **Tools**: Squad Lifecycle Management Tool, A2A Group Communication, Real-time Status Tracker.

#### 3. RedTeamOrchestrator (`offensive_orchestrator`)
- **Role**: Offensive Orchestrator (A2A Client)
- **Description**: Coordinates authorized offensive red team simulations and campaigns.
- **Tools**: Attack Planning Module.

#### 4. ToolingAgent (`tooling`)
- **Role**: Meta-Specialist
- **Description**: Creates, wraps, and fully documents all operational tools needed by the system including sniffers, enumerators, and offensive wrappers.
- **Tools**: Code Generator, MCP Tool Wrapper, Tool Registry.

#### 5. EnvironmentManagerAgent (`environment_manager`)
- **Role**: Meta-Specialist
- **Description**: Manages the local runtime environments (virtual environments, packages, secrets) for all agents to ensure a stable ecosystem.
- **Tools**: Pip Package Manager, Virtual Environment Manager, Dependency Resolver, Environment Variables/Secrets Manager, System Package Checker, Rollback Tool.

### Command & Interface

#### 6. CommandCenterAgent (`command_center`)
- **Role**: Interface
- **Description**: Powers the interactive Command Center dashboard for monitoring, visualization, control, and analytics.
- **Tools**: Real-time Data Streaming Tool, Chart/Graph Generation Tool, Geographic Map/Heatmap Visualization, Alerting System, Command Input Parser, Dashboard State Manager.

### Defensive & Monitoring Specialists

#### 7. WirelessDiscoveryAgent (`discovery`)
- **Role**: Specialist
- **Description**: Performs sweeping scans to discover and inventory BLE, Wi-Fi, and other wireless IoT devices.
- **Tools**: Wireless Sniffer Tools, BLE Enumerator Tools, Packet Capture Tools.

#### 8. BLEIoTFingerprintingAgent (`fingerprinting`)
- **Role**: Specialist
- **Description**: Deeply categorizes discovered devices by protocol, behavior, manufacturer, function, and risk profile.
- **Tools**: GATT Service Explorer, Behavioral Pattern Analyzer, Device Fingerprinting Tools.

#### 9. OffensiveScanDetectorAgent (`offensive_scan_detector`)
- **Role**: Specialist
- **Description**: Continuously monitors the environment for hostile scans, probes, pings, and reconnaissance attempts coming from external/nearby devices.
- **Tools**: Wireless Packet Capture, BLE Adv/Connection Monitor, Wi-Fi Probe Analyzer, Network Traffic Anomaly Detector, Ping Sweep/Port Scan Detector, RSSI Proximity Analyzer, Behavioral Baseline Comparator.

#### 10. TrafficAnomalyDetectionAgent (`traffic_analysis`)
- **Role**: Specialist
- **Description**: Analyzes active wireless traffic for suspicious behavior, payloads, and in-progress attacks.
- **Tools**: Deep Packet Inspection Tools, Anomaly Detection Tools.

#### 11. VulnerabilityAssessmentAgent (`vuln_assessment`)
- **Role**: Specialist
- **Description**: Evaluates fingerprinted devices against known vulnerabilities (CVEs), weak configurations, and assigns risk scores.
- **Tools**: Vulnerability Lookup Tools, Threat Intelligence Tools.

#### 12. ThreatNeutralizationAgent (`neutralization`)
- **Role**: Specialist
- **Description**: Executes targeted defensive neutralization actions (only when explicitly approved or governed by rules of engagement).
- **Tools**: Deauthentication Tools, MAC Blocking Tools, Traffic Control Tools.

#### 13. SecurityForensicsAgent (`forensics`)
- **Role**: Specialist
- **Description**: Handles evidence collection, packet preservation, and forensic timeline generation for incidents.
- **Tools**: Packet Capture Tools, Timeline Builder.

### Offensive Specialists (Red Team)

#### 14. BLEOffensiveAgent (`ble_attacker`)
- **Role**: Specialist
- **Description**: Simulates spoofing, MITM, relay, pairing attacks, and fuzzing specifically targeting BLE infrastructure.
- **Tools**: BLE Spoofing Tools, BLE MITM & Relay Tools, BLE Fuzzer Tools, Advertisement Injection Tools.

#### 15. WiFiOffensiveAgent (`wifi_attacker`)
- **Role**: Specialist
- **Description**: Simulates rogue APs, targeted deauthentication, and packet injection attacks against Wi-Fi networks.
- **Tools**: Deauthentication Tools, Rogue AP Tools, Packet Injection Tools.

#### 16. IoTExploitationAgent (`iot_exploiter`)
- **Role**: Specialist
- **Description**: Performs payload-based offensive exploitation on IoT targets (e.g., testing default credentials, protocol fuzzing, firmware manipulation).
- **Tools**: Credential Testing Tools, Protocol Fuzzer Tools, Firmware Analysis Tools.

---

## 🛠️ Global Tool Integration
Across the system, agents securely interact with common security suites installed on the host OS via wrapped CLI commands or MCP tools. Shared underlying utilities include:
- `Aircrack-ng` suite, `Bettercap`, `Kismet`, `Ubertooth`, `Btlejack`, and `Wireshark/tshark`.
- State is universally persisted in a centralized local SQLite database (`data/tandemwork.db`) allowing agents to pick up where others left off.
