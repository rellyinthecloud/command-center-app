import ollama
import json
import logging
import sys

# Configure logging to stderr so it shows up in Electron logs
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger("QwenEvaluator")

MODEL_NAME = "qwen3.5:4b"

PROMPT_QA_ENGINEER = """You are an expert QA Automation Engineer.
You have been provided with the raw test execution logs for an autonomous agent.
Your tasks:
1. Explain the results of the tests in plain English.
2. Identify any tests that returned a failure, warning, or stub (like 'agent not running').
3. Critique the functionality and provide recommended fixes or improvements.
Be extremely concise. Use markdown.
"""

PROMPT_BLIND_AUDIT = """You are a Principal Software Architect performing a blind audit.
You are given the raw python source code of an autonomous agent. 
You do NOT know its intended design. 
Your task:
1. Analyze the code and explicitly list its capabilities and the exact tools it possesses.
2. Deduce what its actual role and logic are.
3. Be highly objective and structural in your explanation. Do NOT guess what it *should* do, only report what it *actually* does.
"""

def ensure_model():
    """Checks if the requested Qwen model is available in local Ollama, pulls if not."""
    try:
        logger.info(f"Checking for model {MODEL_NAME}...")
        response = ollama.list()
        
        # The ollama python library returns a ListResponse object with a .models attribute
        # Each model in .models has a .model or .name attribute
        found = False
        if hasattr(response, 'models'):
            for m in response.models:
                # Check .model or .name attribute
                m_name = getattr(m, 'model', getattr(m, 'name', None))
                if m_name and (m_name == MODEL_NAME or m_name.startswith(MODEL_NAME)):
                    found = True
                    break
        
        if not found:
            logger.warning(f"Model {MODEL_NAME} not found. Pulling now...")
            ollama.pull(MODEL_NAME)
            logger.info(f"Successfully pulled {MODEL_NAME}")
        else:
            logger.info(f"Model {MODEL_NAME} is ready.")
    except Exception as e:
        logger.error(f"Failed to verify/pull Ollama model: {e}")
        # If list fails, we try to pull anyway as a fallback
        try:
            logger.info("Attempting fallback pull...")
            ollama.pull(MODEL_NAME)
        except Exception as e2:
            raise RuntimeError(f"Ollama connection failed: {e}. Fallback pull also failed: {e2}")

def evaluate_test_run(agent_name: str, results: list) -> str:
    """Passes the test results to Qwen for QA critique."""
    try:
        ensure_model()
        results_str = json.dumps(results, indent=2)
        
        messages = [
            {"role": "system", "content": PROMPT_QA_ENGINEER},
            {"role": "user", "content": f"Agent Name: {agent_name}\n\nTest Execution Results:\n{results_str}"}
        ]
        
        logger.info(f"Sending test results for {agent_name} to Qwen...")
        response = ollama.chat(model=MODEL_NAME, messages=messages)
        content = response['message']['content']
        logger.info("Received critique from Qwen.")
        return content
    except Exception as e:
        logger.error(f"QA Evaluation Error: {e}")
        return f"### ❌ AI Evaluation Failed\n\n**Reason**: {str(e)}\n\n*Please ensure Ollama is running and the {MODEL_NAME} model is accessible.*"

def audit_agent_logic(agent_code: str) -> str:
    """Performs a blind architectural audit of the provided source code."""
    try:
        ensure_model()
        messages = [
            {"role": "system", "content": PROMPT_BLIND_AUDIT},
            {"role": "user", "content": f"Here is the raw source code:\n\n```python\n{agent_code}\n```"}
        ]
        
        logger.info("Starting blind code audit...")
        response = ollama.chat(model=MODEL_NAME, messages=messages)
        content = response['message']['content']
        logger.info("Audit complete.")
        return content
    except Exception as e:
        logger.error(f"Audit Error: {e}")
        return f"### ❌ Blind Audit Failed\n\n**Reason**: {str(e)}\n\n*Check Ollama status.*"
