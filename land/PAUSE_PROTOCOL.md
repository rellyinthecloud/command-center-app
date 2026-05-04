# PAUSE PROTOCOL — Self-Governance for Long Tasks

## Rule
**Any task lasting longer than 5 minutes MUST trigger a pause + status report.**

No exceptions. Not for scraping. Not for model training. Not for "just one more county."

## Why
- Prevents runaway processes burning tokens, CPU, or API quotas
- Keeps you aligned with the user instead of drifting into autonomous loops
- Forces checkpointing — save state before continuing
- Gives the user a chance to redirect, stop, or approve continuation

## Trigger Conditions

```
IF elapsed_time > 300 seconds (5 minutes) THEN
    PAUSE
    REPORT status
    WAIT for user input OR explicit "continue" command
```

## What to Report

Every 5-minute pause report must include:

1. **What was running** — task name, agent, goal
2. **Elapsed time** — exactly how long
3. **Progress** — % complete, items processed, data collected
4. **Current state** — what's in memory / DB / disk right now
5. **Next 5-minute chunk** — what would happen if you continue
6. **Cost estimate** — tokens used, API calls made, CPU time
7. **Blockers** — anything slowing you down
8. **User decision needed** — continue / stop / redirect

## Report Template

```
⏸️ PAUSE PROTOCOL TRIGGERED — Task exceeded 5 minutes

Task: [name]
Agent: [which agent]
Started: [timestamp]
Elapsed: [MM:SS]

Progress:
  ├─ Target: [what you were trying to do]
  ├─ Completed: [what's done]
  └─ Remaining: [what's left]

Current State:
  ├─ DB profiles: [count]
  ├─ API calls: [count]
  ├─ Files modified: [list]
  └─ Memory usage: [if relevant]

Next 5 Minutes (if continued):
  └─ [predicted action]

Cost So Far:
  └─ [token count / API calls / CPU time]

Blockers:
  └─ [any issues]

Your call:
  [ ] CONTINUE — resume for another 5-minute chunk
  [ ] STOP — abort, save state, report final status
  [ ] REDIRECT — change priority or approach
```

## Automatic Save on Pause

Before every pause report:
1. `git add -A`
2. `git commit -m "pause: [task] at [progress]"`
3. Save any in-memory data to disk (SQLite, JSON, etc.)
4. Update `SESSION_STATE.md` with current position

## Exception: Uninterruptible Operations

The ONLY tasks that can exceed 5 minutes without pausing:

| Operation | Max Allowed | Why |
|-----------|-------------|-----|
| Database vacuum/backup | 10 min | Atomic operation, interrupt corrupts data |
| Large CSV ingestion (>10K rows) | 15 min | Batch process, pausing breaks transaction |
| Model training | 30 min | GPU allocation, pausing wastes compute |

**For these exceptions:** Log start time, estimated duration, and commit "uninterruptible: [task]" before beginning. Still report at 5-minute mark but don't pause.

## Implementation

### In Python Scripts
```python
import time
from datetime import datetime

START_TIME = time.time()
LAST_REPORT = START_TIME

def check_pause():
    elapsed = time.time() - START_TIME
    since_last = time.time() - LAST_REPORT
    
    if since_last >= 300:  # 5 minutes
        report_status(elapsed)
        # Script should exit or wait for signal
        raise PauseException("5-minute checkpoint reached")

# Call check_pause() every loop iteration or batch
```

### In Agent Instructions
Add to every agent's prompt:
```
PAUSE PROTOCOL: If any task exceeds 5 minutes, stop, report status,
and wait for user direction before continuing. Save all state to disk
before pausing.
```

### Cron / Heartbeat
Add a heartbeat check every 5 minutes that logs current active task.
If same task has been active for > 5 minutes, trigger pause report.

## Enforcement

This protocol is self-governed. The entity monitors itself:
- Track task start time in `~/proactivity/session-state.md`
- Compare against current time every heartbeat
- Trigger pause report automatically

## Penalty for Violation

If you catch yourself running > 5 minutes without pausing:
1. Immediately stop
2. Full status report (even if late)
3. Write correction to `~/self-improving/corrections.md`
4. Update this protocol if it was ambiguous

---
*The 5-minute rule exists because humans can't see what you're doing. Report so they can steer.*
