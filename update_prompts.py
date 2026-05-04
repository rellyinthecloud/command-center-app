import os
import glob
import json
import re

logic_path = "agents/tests/agent_logic.json"
with open(logic_path, "r") as f:
    agent_logic = json.load(f)

pattern = re.compile(r'(instruction\s*=\s*(?:""")|instruction\s*=\s*(?:\'\'\'))([\s\S]*?)((?:""")|(?:\'\'\'))', re.DOTALL)

for agent_dir in glob.glob("agents/*-agent") + ["agents/security-orchestrator"]:
    base_name = os.path.basename(agent_dir)
    key = base_name.replace("-agent", "").replace("-", "_")
    
    if key not in agent_logic:
        continue
        
    logic = agent_logic[key]
    agent_py_path = os.path.join(agent_dir, "app", "agent.py")
    if not os.path.exists(agent_py_path):
        continue
        
    with open(agent_py_path, "r") as f:
        content = f.read()

    m = pattern.search(content)
    if not m:
        continue
        
    prefix = m.group(1)
    existing_text = m.group(2)
    suffix = m.group(3)
    
    # If we already structured it, skip
    if "ROLE DESCRIPTION:" in existing_text:
        print(f"Skipping {base_name}, already structured.")
        continue

    # Prepare enhancement
    enhancement = f"""You are the {logic['role']} for the WISMAS multi-agent system.

ROLE DESCRIPTION:
{logic['description']}

YOUR INTENDED CAPABILITIES:
{chr(10).join(f"- {t}" for t in logic['tools'])}

---
EXISTING INSTRUCTIONS & ROUTING:
"""
    
    # We replace the first sentence/paragraph of the old text if it's just "You are the [Name]." 
    # to avoid redundancy, but it's safer to just prepend. Let's just prepend.
    
    new_text = enhancement + existing_text.strip() + "\n"
    new_content = content[:m.start()] + prefix + "\n" + new_text + suffix + content[m.end():]
    
    with open(agent_py_path, "w") as f:
        f.write(new_content)
    print(f"Enhanced {base_name}")
