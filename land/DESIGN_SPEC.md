# DESIGN_SPEC.md — Land Intelligence Entity

## Overview
A living, profit-driven land intelligence system. Multi-agent ADK architecture that ingests, assimilates, and analyzes land data from nationwide sources to identify undervalued parcels with maximum profit potential.

## Core Purpose
Transform raw land data into actionable profit intelligence. $2,000 → lifetime investment through pure software awareness.

## Agent Team
| Agent | Role | Model |
|-------|------|-------|
| **Orchestrator** | Routes tasks, tracks state, enforces constitution | Gemini Flash |
| **ResearchAgent** | Nationwide OSINT reconnaissance on land data sources | Gemini Flash |
| **OSINTAgent** | County/parcel-level public records scraping | Gemini Flash |
| **DataIngestionAgent** | ETL pipelines, normalization, validation | Gemini Pro |
| **ProfitAnalysisAgent** | ML/NN profit scoring, risk assessment | Gemini Pro |
| **SurveyAgent** | Water tables, mineral rights, geological surveys | Gemini Flash |

## Data Sources (Phase 1)
- County assessor records (nationwide)
- USGS water tables / aquifer data
- BLM land records
- FEMA flood maps / disaster history
- Census Bureau demographic projections
- Zoning maps (city/county level)
- Oil/mineral lease data (state BLM)
- Historical sale prices (Zillow API, Redfin)
- EPA environmental data
- NOAA climate projections

## Data Model: LandProfile
```python
class LandProfile:
    parcel_id: str  # Unique composite key
    address: GeoAddress
    ownership: OwnershipRecord
    zoning: ZoningClassification
    water: WaterData
    minerals: MineralRights
    disasters: DisasterHistory
    demographics: DemographicProjection
    profit_score: ProfitScore  # NN-computed 0-100
    risk_score: RiskScore      # Composite 0-100
    confidence: float          # Data completeness 0-1
```

## Constraints & Safety
- No scraping behind paywalls without account
- Respect robots.txt / rate limits
- No PII exposure in logs
- All external calls through typed tool interfaces
- Error handling mandatory on every tool

## Success Criteria
- Identify 10+ undervalued parcels per week
- Profit score correlation with actual sale prices > 0.7
- Data ingestion pipeline uptime > 99%
- Full county coverage within 6 months
