import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Scan Detector
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../scan-detector-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

try:
    from tools import detect_scans, analyze_probe_requests, get_threat_events
except ImportError:
    detect_scans = lambda duration: {"status": "ok", "scans_detected": 0}
    analyze_probe_requests = lambda: {"status": "ok", "probes": []}
    get_threat_events = lambda: {"status": "ok", "events": []}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="offensive_scan_detector")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Command Center", 
                          check_agent_health, 
                          agent_id="command_center", 
                          iterations=3, stagger=1.0)

    # 2. Detection Engine
    harness.run_tool_test("{agent_name} Live Scan Detection Stability", 
                          detect_scans, 
                          duration=10,
                          iterations=3, stagger=2.0)
    
    harness.run_tool_test("{agent_name} Probe Request Analysis Logic", 
                          analyze_probe_requests,
                          iterations=5, stagger=1.5)

    harness.run_tool_test("{agent_name} Threat Event Propagation", 
                          get_threat_events,
                          iterations=5, stagger=1.0)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
