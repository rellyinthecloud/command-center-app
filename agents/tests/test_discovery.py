import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Discovery
discovery_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../discovery-agent/app"))
if discovery_path not in sys.path:
    sys.path.insert(0, discovery_path)

from tools import scan_wifi, scan_ble, list_known_devices, set_monitor_mode
from agents.tests.test_orchestrator import check_agent_health # reuse health check

def main():
    print(f"Initializing {os.path.basename(__file__)}...")
    harness = TestHarness(agent_id="discovery")
    
    # 1. Connectivity Check (Cross-Agent)
    # Discovery needs the Bridge to report devices
    harness.run_tool_test("Connectivity: {agent_name} -> Event Bridge", 
                          check_agent_health, 
                          agent_id="command_center", 
                          iterations=3, stagger=1.5)

    # 2. Wireless Capability Tests
    harness.run_tool_test("{agent_name} Wi-Fi Scanning Accuracy", 
                          scan_wifi, 
                          interface="wlan0", 
                          iterations=5, stagger=2.0)
    
    harness.run_tool_test("{agent_name} BLE Discovery Reliability", 
                          scan_ble, 
                          duration=5, 
                          iterations=3, stagger=2.0)

    # 3. Mode Management
    harness.run_tool_test("{agent_name} Monitor Mode Toggle", 
                          set_monitor_mode, 
                          interface="wlan0", action="enable",
                          iterations=2, stagger=3.0)
    
    # 4. Inventory Retrieval
    harness.run_tool_test("{agent_name} Knowledge Base Retrieval", 
                          list_known_devices, 
                          protocol="wifi",
                          iterations=5, stagger=1.5)

    harness.finish_and_evaluate()
    print("\nTest run complete.")

if __name__ == "__main__":
    main()
