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
        self.total_attempts = 0
        self.total_successes = 0
        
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

    def run_tool_test(self, test_name, func, *args, iterations=3, stagger=1.0, validate_fn=None, **kwargs):
        """Runs a tool function multiple times to test for accuracy and logs results."""
        # Dynamic Heading Fix
        display_name = test_name.replace("{agent_name}", self.agent_id.replace("_", " ").title())
        
        print(f"Running: {display_name} ({iterations} iterations)")
        evt_id = self.send_event(display_name, "RUNNING", f"Executing tool {iterations} times to calculate accuracy...")
        
        success_count = 0
        last_output = None
        durations = []
        
        for i in range(iterations):
            start = time.time()
            try:
                res = func(*args, **kwargs)
                dur = time.time() - start
                durations.append(dur)
                last_output = res
                
                # Validation
                is_valid = True
                if validate_fn:
                    is_valid, _ = validate_fn(res)
                else:
                    if isinstance(res, dict):
                        if res.get('status') in ['error', 'unreachable', 'no_results']:
                            is_valid = False
                        if "not running" in str(res).lower() or "not yet running" in str(res).lower():
                            is_valid = False
                
                if is_valid:
                    success_count += 1
                    self.total_successes += 1
                
            except Exception as e:
                last_output = str(e)
            
            self.total_attempts += 1
            if i < iterations - 1:
                time.sleep(0.2) # Micro-stagger between iterations
        
        accuracy = (success_count / iterations) * 100
        status = "PASS" if accuracy > 80 else "FAIL" if accuracy < 20 else "WARN"
        
        avg_dur = sum(durations) / len(durations) if durations else 0
        
        # Format the result detail
        if isinstance(last_output, (dict, list)):
            out_str = json.dumps(last_output, indent=2)
            out_md = f"```json\n{out_str}\n```"
        else:
            out_md = f"{str(last_output)}"

        details = (
            f"**Task Accuracy**: {accuracy:.1f}%\n"
            f"**Avg Duration**: {avg_dur:.2f}s\n\n"
            f"### Final Iteration Output\n{out_md}"
        )
            
        self.send_event(display_name, status, details, event_id=evt_id)
        self.results.append({"test_name": display_name, "status": status, "accuracy": accuracy})
        
        # Stagger between different tests
        if stagger > 0:
            time.sleep(stagger)
            
        return accuracy >= 80

    def finish_and_evaluate(self):
        """Sends the results to Qwen for QA critique and reports total accuracy."""
        total_accuracy = (self.total_successes / self.total_attempts * 100) if self.total_attempts > 0 else 0
        
        summary_details = f"**Total Run Accuracy**: {total_accuracy:.1f}%\n\n"
        print(f"[*] Total Accuracy: {total_accuracy:.1f}%")
        
        print("[*] Running AI Test Critique via Qwen...")
        evt_id = self.send_event("Total Performance & AI Critique", "RUNNING", summary_details + "Evaluating anomalies...")
        
        try:
            import qwen_evaluator
            critique = qwen_evaluator.evaluate_test_run(self.agent_id, self.results)
            self.send_event("Total Performance & AI Critique", "PASS", summary_details + critique, event_id=evt_id)
        except Exception as e:
            self.send_event("Total Performance & AI Critique", "WARN", summary_details + f"AI Evaluation Failed: {e}", event_id=evt_id)

