import urllib.request
import urllib.error
import json
import subprocess
import webbrowser
import time
import os
import uuid

PORT = 8088
BASE_URL = f"http://localhost:{PORT}"

class TestHarness:
    def __init__(self, agent_id):
        self.agent_id = agent_id
        self.results = []
        
        # Verify the dashboard is running before starting logs
        try:
            urllib.request.urlopen(f"{BASE_URL}/health", timeout=0.5)
        except Exception:
            print("[!] Warning: WISMAS Test Canvas Dashboard is not detected.")
            print("[!] To view live logs, launch the dashboard manually via 'python3 agents/tests/launch_dashboard.py'")

    def send_event(self, test_name, status, details, event_id=None):
        if event_id is None:
            event_id = str(uuid.uuid4())
            
        data = {
            "id": event_id,
            "agent": self.agent_id,
            "test_name": test_name,
            "status": status,
            "details": str(details)
        }
        
        try:
            req = urllib.request.Request(
                f"{BASE_URL}/api/log", 
                data=json.dumps(data).encode('utf-8'), 
                headers={'Content-Type': 'application/json'}
            )
            urllib.request.urlopen(req, timeout=2)
        except Exception as e:
            print(f"Failed to send event to canvas: {e}")
            
        return event_id

    def run_tool_test(self, test_name, func, *args, validate_fn=None, **kwargs):
        """Runs a tool function and logs it visually on the canvas."""
        print(f"Running: {test_name}")
        evt_id = self.send_event(test_name, "RUNNING", "Executing tool...")
        start = time.time()
        
        try:
            res = func(*args, **kwargs)
            dur = time.time() - start
            
            # Strict Validation
            status = "PASS"
            if validate_fn:
                valid, msg = validate_fn(res)
                if not valid:
                    status = "FAIL"
                    res = f"VALIDATION FAILED: {msg}\n\nActual Result:\n{res}"
            else:
                # Fallback strict check: if a tool returns an explicit error or empty stub
                if isinstance(res, dict):
                    if res.get('status') in ['error', 'unreachable', 'no_results']:
                        status = "WARN"
                    if "not running" in str(res).lower() or "not yet running" in str(res).lower():
                        status = "FAIL"
                        res = "Agent offline stub returned."

            if isinstance(res, dict) or isinstance(res, list):
                json_str = json.dumps(res, indent=2)
                details = f"**Duration**: {dur:.2f}s\n\n### Output\n```json\n{json_str}\n```"
            else:
                details = f"**Duration**: {dur:.2f}s\n\n### Output\n{str(res)}"
                
            self.send_event(test_name, status, details, event_id=evt_id)
            self.results.append({"test_name": test_name, "status": status, "output": res})
            return status == "PASS"
            
        except Exception as e:
            dur = time.time() - start
            details = f"Duration: {dur:.2f}s\n\nEXCEPTION:\n{str(e)}"
            self.send_event(test_name, "FAIL", details, event_id=evt_id)
            self.results.append({"test_name": test_name, "status": "FAIL", "output": str(e)})
            return False

    def finish_and_evaluate(self):
        """Sends the results to Qwen for QA critique."""
        print("[*] Running AI Test Critique via Qwen...")
        evt_id = self.send_event("Qwen AI QA Critique", "RUNNING", "Evaluating test run anomalies and suggesting fixes...")
        try:
            import qwen_evaluator
            critique = qwen_evaluator.evaluate_test_run(self.agent_id, self.results)
            self.send_event("Qwen AI QA Critique", "PASS", critique, event_id=evt_id)
        except Exception as e:
            self.send_event("Qwen AI QA Critique", "WARN", f"AI Evaluation Failed: {e}", event_id=evt_id)
