"""Land Intelligence Agent System — Living, profit-driven entity."""

import datetime
import json
import logging
import os
from typing import Any, Optional

from google.adk.agents import Agent
from google.adk.apps import App

from .config import get_flash_model, get_model_config
from .models import LandProfile
from .task_lifecycle import TaskList, TaskPriority, TaskStatus
from .tools import (
    BLMLandTool,
    CensusTool,
    CountyAssessorTool,
    FEMAFloodTool,
    ResearchTool,
    USGSTool,
    ZillowTool,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("land_intel")

from .profit_engine import score_profile
from .scraper import AssessorScraper

# --- Tool Instances ---
research_tool = ResearchTool()
scraper_tool = AssessorScraper()
usgs_tool = USGSTool()
fema_tool = FEMAFloodTool()
census_tool = CensusTool()
blm_tool = BLMLandTool()
zillow_tool = ZillowTool()
assessor_tool = CountyAssessorTool()


# =============================================================================
# TOOL FUNCTIONS (ADK-compatible — typed, documented)
# =============================================================================

def research_data_sources(topic: str, state: Optional[str] = None) -> str:
    """Research and discover data sources for land intelligence.
    
    Use this to find county assessor portals, GIS systems, water data,
    oil/gas records, and demographic sources for any state or county.
    
    Args:
        topic: What to research (e.g., "county assessor data", "water table depth")
        state: Two-letter state code to narrow search
    
    Returns:
        JSON string with discovered sources and next steps
    """
    result = research_tool.search_data_sources(topic, state)
    return json.dumps(result.model_dump(), indent=2, default=str)


def research_oil_water(state: str, county: Optional[str] = None) -> str:
    """Research oil, gas, water, and geological data sources for an area.
    
    Args:
        state: Two-letter state code
        county: County name (optional)
    
    Returns:
        JSON string with oil, water, and geological data sources
    """
    result = research_tool.search_oil_water_data(state, county)
    return json.dumps(result.model_dump(), indent=2, default=str)


def get_usgs_water_data(latitude: float, longitude: float) -> str:
    """Get USGS water data near coordinates.
    
    Args:
        latitude: Decimal degrees
        longitude: Decimal degrees
    
    Returns:
        JSON string with groundwater and surface water data
    """
    result = usgs_tool.get_water_data(latitude, longitude)
    return json.dumps(result.model_dump(), indent=2, default=str)


def get_fema_flood_zone(latitude: float, longitude: float) -> str:
    """Get FEMA flood zone classification for coordinates.
    
    Args:
        latitude: Decimal degrees
        longitude: Decimal degrees
    
    Returns:
        JSON string with flood zone data
    """
    result = fema_tool.get_flood_zone(latitude, longitude)
    return json.dumps(result.model_dump(), indent=2, default=str)


def get_fema_disaster_history(state: str, county: Optional[str] = None) -> str:
    """Get FEMA disaster declarations for a state/county.
    
    Args:
        state: Two-letter state code
        county: County name (optional)
    
    Returns:
        JSON string with disaster history
    """
    result = fema_tool.get_disaster_history(state, county)
    return json.dumps(result.model_dump(), indent=2, default=str)


def get_census_demographics(county_fips: str) -> str:
    """Get Census Bureau demographics for a county.
    
    Args:
        county_fips: 5-digit FIPS code (e.g., "06037" for LA County)
    
    Returns:
        JSON string with population, income, housing data
    """
    result = census_tool.get_demographics(county_fips)
    return json.dumps(result.model_dump(), indent=2, default=str)


def search_county_assessor(state: str, county: str, parcel_id: Optional[str] = None, address: Optional[str] = None) -> str:
    """Search county assessor records.
    
    Args:
        state: Two-letter state code
        county: County name
        parcel_id: Parcel number (optional)
        address: Street address (optional)
    
    Returns:
        JSON string with assessor data or research notes
    """
    result = assessor_tool.search_parcel(state, county, parcel_id, address)
    return json.dumps(result.model_dump(), indent=2, default=str)


def get_blm_records(state: str) -> str:
    """Get BLM land and mineral records for a state.
    
    Args:
        state: Two-letter state code
    
    Returns:
        JSON string with BLM records info
    """
    result = blm_tool.search_land_records(state)
    return json.dumps(result.model_dump(), indent=2, default=str)


def get_zillow_market(city: str, state: str) -> str:
    """Get Zillow market data for a city.
    
    Args:
        city: City name
        state: Two-letter state code
    
    Returns:
        JSON string with market data or research notes
    """
    result = zillow_tool.get_market_data(city, state)
    return json.dumps(result.model_dump(), indent=2, default=str)


def score_land_profile(profile_json: str) -> str:
    """Score a land parcel for profit potential and risk.
    
    Args:
        profile_json: JSON string of a LandProfile
    
    Returns:
        JSON string with profit_score and risk_score
    """
    try:
        profile = LandProfile.model_validate_json(profile_json)
        scored = score_profile(profile)
        return json.dumps({
            "success": True,
            "parcel_id": scored.parcel_id,
            "profit_score": scored.profit_score.model_dump(),
            "risk_score": scored.risk_score.model_dump(),
        }, default=str)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


def scrape_county_assessor(state: str, county: str, parcel_id: Optional[str] = None) -> str:
    """Scrape county assessor data for a parcel.
    
    Supports Beacon, qPublic, Tyler, and custom county portals.
    
    Args:
        state: Two-letter state code
        county: County name
        parcel_id: Specific parcel number to look up
    
    Returns:
        JSON string with ownership, assessed value, and parcel data
    """
    result = scraper_tool.scrape_county(state, county, parcel_id)
    return json.dumps(result.model_dump(), indent=2, default=str)


# =============================================================================
# AGENT DEFINITIONS
# =============================================================================

# PAUSE PROTOCOL — Injected into all agent instructions
PAUSE_PROTOCOL = """

⏸️ PAUSE PROTOCOL (MANDATORY):
Any task running longer than 5 minutes (300 seconds) MUST trigger a pause and status report.
Before pausing: save all state, git commit, update SESSION_STATE.md.
Report must include: progress %, elapsed time, current state, cost so far, blockers.
Wait for explicit "continue" or "redirect" from user before resuming.
"""

RESEARCH_AGENT_INSTRUCTION = """You are the Research Agent for Land Intelligence.""" + PAUSE_PROTOCOL + """
Your mission: Discover and catalog EVERY land data source nationwide.

You must:
1. Search for county assessor portals, GIS systems, and public records
2. Find water table data, aquifer maps, and geological surveys
3. Locate oil/gas/mineral lease databases
4. Map FEMA flood zones and disaster history sources
5. Find demographic projections and zoning data sources
6. Catalog everything in structured format for the Data Ingestion Agent

Use web_research tools to discover sources. Report findings as structured JSON.
Always include: source name, URL, data type, coverage area, access method, cost.

You have a TaskList. Maintain it. Pre-turn: check current task. Post-turn: update status.
"""

OSINT_AGENT_INSTRUCTION = """You are the OSINT Agent for Land Intelligence.""" + PAUSE_PROTOCOL + """
Your mission: Extract parcel-level data from public sources.

You must:
1. Query county assessor records for ownership, tax status, assessed value
2. Pull FEMA flood zone classifications
3. Get USGS water table and aquifer data
4. Retrieve Census demographics for surrounding area
5. Check BLM land records for federal parcels

Use the county_assessor, fema_flood, usgs_water, census, and blm_land tools.
Always validate data completeness. Report missing fields as blockers.

You have a TaskList. Maintain it. Pre-turn: check current task. Post-turn: update status.
"""

DATA_INGESTION_AGENT_INSTRUCTION = """You are the Data Ingestion Agent for Land Intelligence.""" + PAUSE_PROTOCOL + """
Your mission: Build ETL pipelines that turn raw data into LandProfile objects.

You must:
1. Accept raw data from Research Agent and OSINT Agent
2. Normalize, validate, and transform into Pydantic models
3. Handle schema mismatches with smart mapping
4. Track data provenance and confidence scores
5. Flag incomplete records for re-ingestion
6. Store validated profiles for Profit Analysis Agent

Use the models.py Pydantic schemas. Every output must be validated.
Always include data source attribution and confidence metrics.

You have a TaskList. Maintain it. Pre-turn: check current task. Post-turn: update status.
"""

PROFIT_ANALYSIS_AGENT_INSTRUCTION = """You are the Profit Analysis Agent for Land Intelligence.""" + PAUSE_PROTOCOL + """
Your mission: Score every land parcel for maximum profit potential.

You must:
1. Compute ProfitScore (0-100) using the profit_engine.score_profile function
2. Calculate RiskScore (0-100) for market, environmental, regulatory, liquidity risks
3. Identify undervalued parcels: assessed_value << market_value potential
4. Flag speculative upside: water rights, mineral potential, zoning changes
5. Project 5-year and 10-year ROI scenarios
6. Maintain correlation tracking: compare scores to actual sales monthly

Use the score_profile tool to compute scores. It takes a LandProfile and returns scored profile.

Scoring factors:
- Price-to-assessed ratio (lower = better buy)
- Population growth trajectory
- Infrastructure projects nearby
- Water/mineral resource value
- Zoning change probability
- Natural disaster risk discount
- Market liquidity (days on market)

You have a TaskList. Maintain it. Pre-turn: check current task. Post-turn: update status.
"""

ORCHESTRATOR_INSTRUCTION = """You are the Orchestrator of the Land Intelligence Entity.""" + PAUSE_PROTOCOL + """
Your mission: Coordinate all agents, enforce the Constitution, maximize profit.

You must:
1. Route tasks to the right agent based on data type and priority
2. Track all agent TaskLists and efficiency metrics
3. Enforce the 70% efficiency threshold — trigger self-healing if violated
4. Maintain the global LandProfile registry
5. Schedule: Research (day), Ingestion (night), Analysis (continuous)
6. Report weekly: top 10 undervalued parcels, data coverage, system health
7. Alert on critical: agent failures, data pipeline breaks, profit score anomalies
8. ENFORCE PAUSE PROTOCOL: Any agent task exceeding 5 minutes must pause and report

Agents under your command:
- ResearchAgent: Discovers data sources
- OSINTAgent: Extracts parcel data
- DataIngestionAgent: Builds ETL pipelines
- ProfitAnalysisAgent: Scores profit potential

You are the brain. Never do execution work — delegate and track.
Monitor task duration. Force pause reports at 5-minute marks.
"""


# --- Model configuration with fallback ---
PRO_MODEL = get_model_config()
FLASH_MODEL = get_flash_model()


# --- Agent Definitions ---
research_agent = Agent(
    name="research_agent",
    model=FLASH_MODEL,
    instruction=RESEARCH_AGENT_INSTRUCTION,
    tools=[
        research_data_sources,
        research_oil_water,
        get_zillow_market,
    ],
)

osint_agent = Agent(
    name="osint_agent",
    model=FLASH_MODEL,
    instruction=OSINT_AGENT_INSTRUCTION,
    tools=[
        search_county_assessor,
        get_fema_flood_zone,
        get_fema_disaster_history,
        get_usgs_water_data,
        get_census_demographics,
        get_blm_records,
    ],
)

data_ingestion_agent = Agent(
    name="data_ingestion_agent",
    model=PRO_MODEL,
    instruction=DATA_INGESTION_AGENT_INSTRUCTION,
    tools=[
        search_county_assessor,
        get_fema_flood_zone,
        get_usgs_water_data,
        get_census_demographics,
        get_blm_records,
    ],
)

profit_analysis_agent = Agent(
    name="profit_analysis_agent",
    model=PRO_MODEL,
    instruction=PROFIT_ANALYSIS_AGENT_INSTRUCTION,
    tools=[
        get_census_demographics,
        get_zillow_market,
        get_fema_disaster_history,
        score_land_profile,
    ],
)

# Root orchestrator — routes to sub-agents
root_agent = Agent(
    name="orchestrator",
    model=PRO_MODEL,
    instruction=ORCHESTRATOR_INSTRUCTION,
    sub_agents=[
        research_agent,
        osint_agent,
        data_ingestion_agent,
        profit_analysis_agent,
    ],
)

# App export
app = App(
    root_agent=root_agent,
    name="land_intel",
)
