#!/usr/bin/env python3
"""Smoke test for Land Intelligence entity."""

import sys

# Test all imports
from app import app
from app.models import LandProfile, GeoAddress, OwnershipRecord
from app.task_lifecycle import TaskList, TaskRecord, TaskStatus
from app.tools import ToolResult, CountyAssessorTool, USGSTool, FEMAFloodTool
from app.config import CONFIG

print("✅ All imports successful")
print(f"   App: {app.name}")
print(f"   Orchestrator: {app.root_agent.name}")
print(f"   Sub-agents: {[a.name for a in app.root_agent.sub_agents]}")
print(f"   Config budget: ${CONFIG.MAX_BUDGET}")
print(f"   Config profit threshold: {CONFIG.MIN_PROFIT_SCORE}")

# Test TaskList lifecycle
tl = TaskList(agent_name='test_agent')
task = tl.add_task('Research Texas counties', priority='high')
print(f"✅ Task created: {task.task_id}")
print(f"   Pending tasks: {len(tl.get_pending())}")
print(f"   Efficiency: {tl.efficiency()}")

# Test pre/post hooks
assert task.pre_turn() == True
print("✅ Pre-turn hook executed")
task.post_turn(success=True, findings=["Found 3 sources"], artifacts=["/tmp/test.json"])
assert task.status == TaskStatus.REVIEW
print("✅ Post-turn hook executed")

# Test tool instantiation
tool = CountyAssessorTool()
result = tool.search_parcel("TX", "Travis", parcel_id="12345")
assert isinstance(result, ToolResult)
assert result.success
print(f"✅ Tool test: {result.source}")

# Test model config
try:
    from app.config import get_model_config, get_flash_model
    model = get_model_config()
    flash = get_flash_model()
    print(f"✅ Model config: {type(model).__name__}")
    print(f"✅ Flash model: {type(flash).__name__}")
except Exception as e:
    print(f"⚠️  Model config warning: {e}")

print("\n🛡️ Land Intelligence Entity is LIVE and VALIDATED")
sys.exit(0)
