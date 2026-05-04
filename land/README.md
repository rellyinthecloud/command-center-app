# Land Intelligence Entity 🛡️

A living, profit-driven land intelligence system built on Google ADK. Multi-agent architecture that ingests, assimilates, and analyzes land data from nationwide sources to identify undervalued parcels with maximum profit potential.

## Architecture

```
Orchestrator (brain)
├── ResearchAgent — Discovers data sources nationwide
├── OSINTAgent — Extracts parcel-level public records
├── DataIngestionAgent — ETL pipelines, normalization, validation
└── ProfitAnalysisAgent — ML/NN profit scoring, risk assessment
```

## Quick Start

```bash
cd land-intel
agents-cli install           # Install deps
uv run python test_smoke.py  # Validate entity
cp .env.template .env       # Configure API keys
```

## Environment

| Variable | Purpose |
|----------|---------|
| `GOOGLE_API_KEY` | Gemini API (direct) |
| `GOOGLE_CLOUD_PROJECT` | Vertex AI (GCP) |
| `OLLAMA_BASE_URL` | Local model fallback |
| `CENSUS_API_KEY` | Census Bureau API |
| `ZILLOW_API_KEY` | Zillow partner API |

## Data Sources (Phase 1 — 9 cataloged)

| Source | Type | Confidence |
|--------|------|------------|
| FEMA Disaster API | federal | 0.9 |
| Regrid.com | commercial | 0.9 |
| Census ACS API | demographic | 0.85 |
| USGS NWIS | water | 0.8 |
| TX Railroad Commission | oil_gas | 0.8 |
| BLM GLO | federal | 0.6 |

## Constitution

See `AGENTIC_CONSTITUTION.md` — binding rules for all agents. Mission lock, component architecture, type safety, error handling, living data, profit maximization, 24/7 operation.

## Status

- ✅ Multi-agent ADK architecture
- ✅ 7 typed tools (CountyAssessor, USGS, FEMA, Census, BLM, Zillow, Research)
- ✅ Pydantic data models (LandProfile, ProfitScore, RiskScore)
- ✅ Task lifecycle with pre/post hooks
- ✅ Model fallback (Vertex → Gemini API → Ollama)
- ✅ Phase 1 research: 9 sources cataloged, FEMA real data captured
- 🔄 Next: Expand to 200+ sources, build county assessor scrapers, profit scoring

---

*Born: 2026-05-02 | Mission: Turn $2,000 into generational wealth through software intelligence*
