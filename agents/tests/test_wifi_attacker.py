import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Wi-Fi Attacker
wifi_attacker_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../wifi-attacker-agent/app"))
if wifi_attacker_path not in sys.path:
    sys.path.insert(0, wifi_attacker_path)

from tools import deauth_attack, rogue_ap, probe_capture, beacon_flood
from agents.tests.test_orchestrator import check_agent_health

def main():
    print(f"Initializing {os.path.basename(__file__)}...")
    harness = TestHarness(agent_id="wifi_attacker")
    
    # 1. Connectivity Check
    harness.run_tool_test("Connectivity: {agent_name} -> Orchestrator", 
                          check_agent_health, 
                          agent_id="orchestrator", 
                          iterations=3, stagger=1.5)

    # 2. Defensive/Recon Capabilities
    harness.run_tool_test("{agent_name} Probe Capture Success Rate", 
                          probe_capture, 
                          duration=5, interface="wlan0mon",
                          iterations=5, stagger=2.0)
    
    # 3. Offensive Capabilities
    harness.run_tool_test("{agent_name} Deauth Attack Verification", 
                          deauth_attack, 
                          bssid="00:11:22:33:44:55", client_mac="FF:FF:FF:FF:FF:FF",
                          iterations=3, stagger=3.0)

    harness.run_tool_test("{agent_name} Rogue AP Deployment", 
                          rogue_ap, 
                          ssid="WISMAS_OFFENSIVE", channel=1,
                          iterations=2, stagger=5.0) # Longer delay for AP spin-up

    harness.run_tool_test("{agent_name} Beacon Flooding Stability", 
                          beacon_flood, 
                          ssid_prefix="WISMAS_FAKE", count=5,
                          iterations=5, stagger=2.0)

    harness.finish_and_evaluate()
    print("\nTest run complete.")

if __name__ == "__main__":
    main()
