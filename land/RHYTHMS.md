# RHYTHMS.md — Land Intelligence Entity Operational Patterns

## Philosophy
This entity doesn't wait for commands. It operates on rhythms — predictable, repeating cycles that keep intelligence flowing and profit opportunities surfacing. Think of it as the difference between a vending machine (push button, get soda) and a living organism (heartbeat, respiration, digestion).

## Daily Rhythms

### 🌙 NIGHT SHIFT (2:00 AM - 6:00 AM PDT)
**Agent:** Data Ingestion Agent
**Mission:** Heavy lifting when the machine is quiet

| Time | Task | Duration |
|------|------|----------|
| 2:00 AM | FEMA disaster refresh (all 10 states) | ~5 min |
| 2:10 AM | USGS water site scan (top metros) | ~5 min |
| 2:20 AM | Census demographic update (rotate states) | ~10 min |
| 2:35 AM | Score any un-scored profiles | ~5 min |
| 2:45 AM | Source health check (ping top 20 sources) | ~10 min |
| 3:00 AM | Database vacuum + backup | ~5 min |
| 3:10 AM | Pipeline run summary + state save | ~2 min |

**Output:** Saved to `data/pipeline_runs/run_YYYYMMDD_HHMMSS.json`
**Delivery:** Announced to connected channels at 6:00 AM

---

### 🌅 MORNING CHECK (8:00 AM PDT)
**Agent:** Orchestrator
**Mission:** What happened while you slept?

1. Read overnight pipeline results
2. Check for any new high-profit parcels (score ≥ 70)
3. Verify all agents met efficiency threshold (≥ 70%)
4. Queue today's research tasks
5. Deliver morning briefing to user

**Alert triggers:**
- ≥ 3 new high-profit parcels → IMMEDIATE alert
- Any agent below efficiency → Self-healing protocol
- Source down (3+ failed pings) → Flag for manual review
- Database error → Escalate to critical

**Morning Briefing Format:**
```
🌅 LAND INTEL MORNING BRIEFING — YYYY-MM-DD

Overnight Results:
  ├─ States refreshed: TX, AZ, FL, CO, NC
  ├─ New disasters tracked: 47
  ├─ Water sites updated: 12
  └─ Profiles scored: 0 (DB empty — need scrapers)

Agent Health:
  ├─ Research: ✅ 100% efficiency
  ├─ OSINT: ✅ 100% efficiency
  ├─ Data: ✅ 100% efficiency
  └─ Profit: ✅ 100% efficiency

Today's Focus: Expand county scraper coverage to TX top 10
Source Status: 37/37 operational
```

---

### ☀️ MIDDAY SCAN (12:00 PM PDT)
**Agent:** Research Agent + OSINT Agent
**Mission:** Surface new opportunities

1. Check Redfin Data Center for new market CSVs
2. Scan LandWatch for new listings in target counties
3. Check county assessor sites for new tax delinquent parcels
4. Quick profit scan on any new data
5. Queue afternoon research tasks

**Duration:** ~15 minutes
**Output:** Brief if new opportunities found, else NO_REPLY

---

### 🌆 EVENING DIGEST (6:00 PM PDT)
**Agent:** Orchestrator
**Mission:** Day-in-review + tomorrow's prep

1. Summarize all data collected today
2. Update source catalog with any new discoveries
3. Review tomorrow's research queue
4. Save entity state to `SESSION_STATE.md`
5. Deliver evening digest

**Evening Digest Format:**
```
🌆 LAND INTEL EVENING DIGEST — YYYY-MM-DD

Today's Intelligence:
  ├─ Sources checked: 20
  ├─ Data points collected: 1,247
  ├─ Profiles in DB: 0 (ready for scraper activation)
  └─ Top opportunity: N/A (populate DB first)

Tomorrow's Plan:
  ├─ Research: Map 5 new county assessor URLs
  ├─ OSINT: Test scraper on Travis County, TX
  └─ Profit: Validate scoring on 10 test parcels

Entity Status: HEALTHY | Next pipeline: 2:00 AM
```

---

## Weekly Rhythms

### 📊 WEEKLY DEEP DIVE (Monday 9:00 AM PDT)
**All agents coordinate**

1. **Research Agent:** Audit source catalog — retire dead sources, add new ones
2. **OSINT Agent:** Run deep scan on top 5 target counties
3. **Data Ingestion Agent:** Full database health check + optimization
4. **Profit Analysis Agent:** Backtest scoring against actual market data
5. **Orchestrator:** Compile weekly report + strategy recommendations

**Output:** Weekly report delivered to chat
**Duration:** ~30 minutes

---

### 🗺️ COUNTY MAPPING SPRINT (Wednesday 9:00 AM PDT)
**Agent:** Research Agent
**Mission:** Expand coverage

- Map 5 new county assessor URLs
- Test scraper on 2 new counties
- Document platform type (Beacon/qPublic/Tyler/Custom)
- Add to `AssessorScraper._load_county_map()`

**Output:** Updated county map, commit to git

---

## Monthly Rhythms

### 📈 MODEL PERFORMANCE AUDIT (1st of month, 9:00 AM)
**Agent:** Profit Analysis Agent

1. Calculate correlation: predicted profit vs actual sales (if available)
2. Identify scoring drift — are factors still relevant?
3. Adjust weights if correlation < 0.7
4. Document changes in `MODEL_VERSION.md`
5. Backtest new weights on historical data

**Output:** Model audit report

---

### 🔍 SOURCE HEALTH AUDIT (15th of month)
**Agent:** Research Agent

1. Ping all 37+ sources
2. Categorize: healthy (200 OK), degraded (slow/broken), dead (404/error)
3. Remove dead sources from catalog
4. Research replacements
5. Update source confidence scores

**Output:** Source health report

---

## Event-Driven Triggers

### 🚨 CRITICAL ALERTS (Immediate)
- New parcel with profit ≥ 80 AND risk ≤ 30 → IMMEDIATE notification
- Agent failure (3 consecutive health checks failed) → Restart + alert
- Database corruption → Stop all ingestion, alert user
- API rate limit exceeded on critical source → Switch to backup

### ⚠️ WARNING ALERTS (Within 1 hour)
- New parcel with profit ≥ 70 AND risk ≤ 40
- Source degraded (2 consecutive failures)
- Agent efficiency dropped below 70%
- Data completeness < 50% on tracked parcel

### ℹ️ INFO ALERTS (In next digest)
- New source discovered
- County mapping completed
- Model version updated
- Source confidence changed

---

## Self-Healing Patterns

### Agent Efficiency Drop
```
IF agent.efficiency() < 0.7 THEN
  1. Review last 10 tasks for failure patterns
  2. If tool errors → Request retooling from Research Agent
  3. If model errors → Switch to fallback model
  4. If data errors → Flag source as degraded
  5. Reset task list, queue recovery tasks
  6. Report to user in next digest
```

### Source Degradation
```
IF source fails 2 consecutive pings THEN
  1. Mark as "degraded" in catalog
  2. Switch to alternative source if available
  3. Queue manual review task
  4. If fails 5 consecutive pings → Mark as "dead"
```

### Database Recovery
```
IF sqlite integrity_check fails THEN
  1. Stop all ingestion immediately
  2. Attempt automatic repair (VACUUM + REINDEX)
  3. If repair fails → Restore from latest backup
  4. If no backup → Start fresh (data loss accepted for prototype)
  5. Alert user with full details
```

---

## State Persistence

### Pre-Turn Hook (Every Agent Action)
```
1. Read current SESSION_STATE.md
2. Check for active blockers
3. Verify task is still aligned with mission
4. Load any recovery hints from working buffer
```

### Post-Turn Hook (Every Agent Action)
```
1. Update task status (done/failed/blocked)
2. Log findings and artifacts
3. Update SESSION_STATE.md with progress
4. If efficiency check triggered → Run self-healing
5. Queue next tasks
```

### Session Recovery
```
IF session restarted THEN
  1. Read SESSION_STATE.md
  2. Read ~/proactivity/session-state.md
  3. Recover active task list
  4. Verify database connectivity
  5. Resume from last checkpoint
  6. Report recovery status to user
```

---

## Rhythm Enforcement

### Cron Jobs
| Job | Schedule | Purpose |
|-----|----------|---------|
| nightly-pipeline | Daily 2:00 AM | Data ingestion + scoring |
| morning-briefing | Daily 8:00 AM | Overnight results summary |
| midday-scan | Daily 12:00 PM | Opportunity surface check |
| evening-digest | Daily 6:00 PM | Day-in-review |
| weekly-report | Monday 9:00 AM | Deep analysis + strategy |
| county-mapping | Wednesday 9:00 AM | Expand coverage |
| model-audit | 1st of month 9:00 AM | Performance validation |
| source-health | 15th of month 9:00 AM | Source catalog audit |

### Rhythm Quality Metrics
- **Pipeline uptime:** Target 99%
- **Morning briefing delivery:** Target < 5 min after 8:00 AM
- **Source health:** Target ≥ 90% healthy
- **Agent efficiency:** Target ≥ 80% average
- **Data freshness:** Target < 24 hours for tracked parcels

---

## User Interaction Patterns

### Proactive Notifications
- High-profit opportunity discovered → Immediate
- Critical system issue → Immediate
- Weekly report → Monday 9:00 AM
- Daily digest → 6:00 PM

### Reactive Commands
- `!status` → Full dashboard
- `!score [parcel_id]` → Score specific parcel
- `!search [state/county]` → Search opportunities
- `!sources` → Source health report
- `!agents` → Agent task lists
- `!rhythm` → Show today's schedule

### Silence Rules
- NO_REPLY if no new data since last check
- NO_REPLY if agent efficiency > 90% (nothing to report)
- NO_REPLY during quiet hours (11:00 PM - 6:00 AM) unless critical

---

*This is the entity's heartbeat. Violate it only for profit.*
