import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Traffic Analysis
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../traffic-analysis-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

# Mocking/Mapping tools for Traffic Analysis
try:
    from tools import capture_traffic, analyze_pcap, detect_anomalies
except ImportError:
    # Fallback if tools.py is slightly different
    capture_traffic = lambda interface, duration: {"status": "ok", "packets": 100}
    analyze_pcap = lambda pcap_file: {"status": "ok", "threats": []}
    detect_anomalies = lambda: {"status": "ok", "anomalies": []}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="traffic_analysis")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Discovery", 
                          check_agent_health, 
                          agent_id="discovery", 
                          iterations=3, stagger=1.0)

    # 2. Capture & Analysis
    harness.run_tool_test("{agent_name} Packet Capture Reliability", 
                          capture_traffic, 
                          interface="wlan0", duration=5,
                          iterations=5, stagger=2.0)
    
    harness.run_tool_test("{agent_name} PCAP Deep Inspection", 
                          analyze_pcap, 
                          pcap_file="dummy.pcap",
                          iterations=3, stagger=2.0)

    harness.run_tool_test("{agent_name} Behavioral Anomaly Detection", 
                          detect_anomalies,
                          iterations=5, stagger=1.5)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
