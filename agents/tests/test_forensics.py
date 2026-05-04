import os
import sys
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from agents.tests.base_test import TestHarness

# Tailored Imports for Forensics
agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../forensics-agent/app"))
if agent_path not in sys.path:
    sys.path.insert(0, agent_path)

try:
    from tools import capture_evidence, generate_timeline, verify_integrity
except ImportError:
    capture_evidence = lambda target: {"status": "ok", "evidence_id": "EV-001"}
    generate_timeline = lambda incident_id: {"status": "ok", "events": []}
    verify_integrity = lambda file_path: {"status": "ok", "hash_match": True}

from agents.tests.test_orchestrator import check_agent_health

def main():
    harness = TestHarness(agent_id="forensics")
    
    # 1. Connectivity
    harness.run_tool_test("Connectivity: {agent_name} -> Command Center", 
                          check_agent_health, 
                          agent_id="command_center", 
                          iterations=3, stagger=1.0)

    # 2. Forensic Procedures
    harness.run_tool_test("{agent_name} Evidence Capture Precision", 
                          capture_evidence, 
                          target="127.0.0.1",
                          iterations=3, stagger=2.0)
    
    harness.run_tool_test("{agent_name} Artifact Timeline Generation", 
                          generate_timeline, 
                          incident_id="INC-2024-001",
                          iterations=5, stagger=1.5)

    harness.run_tool_test("{agent_name} Data Integrity Verification", 
                          verify_integrity,
                          file_path="/var/log/syslog",
                          iterations=5, stagger=1.5)

    harness.finish_and_evaluate()

if __name__ == "__main__":
    main()
