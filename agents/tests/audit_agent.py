import sys
import os
import json
import urllib.request
import uuid
import glob

# Ensure project root is in sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import agents.tests.qwen_evaluator as qwen_evaluator

PORT = 8088
BASE_URL = f"http://localhost:{PORT}"

def send_event(agent_id, test_name, status, details):
    data = {
        "id": "audit-logic-card",
        "agent": agent_id,
        "test_name": test_name,
        "status": status,
        "details": str(details)
    }
    req = urllib.request.Request(
        f"{BASE_URL}/api/log", 
        data=json.dumps(data).encode('utf-8'), 
        headers={'Content-Type': 'application/json'}
    )
    urllib.request.urlopen(req, timeout=2)

# Mapping of UI IDs to actual directory names in /agents/
DIRECTORY_MAP = {
    "orchestrator": "security-orchestrator",
    "squad_manager": "squad-manager-agent",
    "offensive_orchestrator": "offensive-orchestrator-agent",
    "tooling": "tooling-agent",
    "environment_manager": "environment-manager-agent",
    "command_center": "command-center-agent",
    "discovery": "discovery-agent",
    "fingerprinting": "fingerprinting-agent",
    "offensive_scan_detector": "scan-detector-agent",
    "traffic_analysis": "traffic-analysis-agent",
    "vuln_assessment": "vuln-assessment-agent",
    "neutralization": "neutralization-agent",
    "forensics": "forensics-agent",
    "ble_attacker": "ble-attacker-agent",
    "wifi_attacker": "wifi-attacker-agent",
    "iot_exploiter": "iot-exploiter-agent",
    "data_viz": "data-viz-agent"
}

def main():
    if len(sys.argv) < 2:
        print("Usage: python audit_agent.py <agent_name>")
        sys.exit(1)
        
    agent_id = sys.argv[1]
    
    # Notify UI we are starting the blind audit
    send_event(agent_id, "Blind Logic Audit (Qwen)", "RUNNING", "Reading source code and analyzing via Qwen3.5:4b...")
    
    # Resolve directory name
    dir_name = DIRECTORY_MAP.get(agent_id, agent_id)
    agent_dir = os.path.join(project_root, "agents", dir_name)
    
    if not os.path.exists(agent_dir):
        # try adding '-agent' as a last resort fallback
        if not dir_name.endswith("-agent"):
            agent_dir = os.path.join(project_root, "agents", f"{dir_name}-agent")
            
    if not os.path.exists(agent_dir):
        send_event(agent_id, "Blind Logic Audit (Qwen)", "FAIL", f"Could not find directory for agent {agent_id} at {agent_dir}.")
        sys.exit(1)
            
    # Combine the agent's python files
    code = ""
    # We look for .py files in /app/ or the root of the agent folder
    search_paths = [
        os.path.join(agent_dir, "app", "*.py"),
        os.path.join(agent_dir, "*.py")
    ]
    
    for path_glob in search_paths:
        for py_file in glob.glob(path_glob):
        try:
            with open(py_file, 'r') as f:
                code += f"\n# --- {os.path.basename(py_file)} ---\n"
                code += f.read()
        except Exception as e:
            code += f"\n# Error reading {py_file}: {e}\n"
            
    if not code.strip():
        send_event(agent_name, "Blind Logic Audit (Qwen)", "FAIL", "No python source code found in the agent's app directory.")
        sys.exit(1)
        
    # Send to Qwen
    try:
        critique = qwen_evaluator.audit_agent_logic(code)
        send_event(agent_name, "Blind Logic Audit (Qwen)", "PASS", critique)
    except Exception as e:
        send_event(agent_name, "Blind Logic Audit (Qwen)", "FAIL", f"Error during Qwen evaluation: {e}")

if __name__ == "__main__":
    main()
