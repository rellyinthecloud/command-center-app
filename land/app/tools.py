"""Land Intelligence Tools - Typed, validated, error-handled."""

import json
import logging
from typing import Optional

import requests
from pydantic import BaseModel, ValidationError

from .models import GeoAddress, LandProfile, OwnershipRecord

logger = logging.getLogger("land_intel.tools")


class ToolResult(BaseModel):
    """Standardized tool output with error handling."""

    success: bool
    data: Optional[dict] = None
    error: Optional[str] = None
    source: Optional[str] = None
    confidence: float = 0.0


class BaseTool:
    """Base class for all land intelligence tools."""

    name: str = "base_tool"
    rate_limit_per_minute: int = 60
    timeout: int = 30

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "LandIntel-ResearchBot/1.0 (Data Research Project)",
        })

    def _safe_request(self, url: str, method: str = "GET", **kwargs) -> ToolResult:
        """Execute HTTP request with full error handling."""
        try:
            resp = self.session.request(
                method, url, timeout=self.timeout, **kwargs
            )
            resp.raise_for_status()
            return ToolResult(
                success=True,
                data=resp.json() if "application/json" in resp.headers.get("Content-Type", "") else {"raw": resp.text},
                source=url,
                confidence=1.0,
            )
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error {e.response.status_code} from {url}")
            return ToolResult(success=False, error=f"HTTP {e.response.status_code}: {e.response.text[:200]}", source=url)
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error to {url}")
            return ToolResult(success=False, error="Connection failed", source=url)
        except requests.exceptions.Timeout:
            logger.error(f"Timeout from {url}")
            return ToolResult(success=False, error="Request timeout", source=url)
        except json.JSONDecodeError:
            return ToolResult(success=True, data={"raw": resp.text}, source=url, confidence=0.5)
        except Exception as e:
            logger.exception(f"Unexpected error from {url}")
            return ToolResult(success=False, error=f"Unexpected: {str(e)}", source=url)


class CountyAssessorTool(BaseTool):
    """Tool to query county assessor public records."""

    name = "county_assessor"
    rate_limit_per_minute = 30

    def search_parcel(self, state: str, county: str, parcel_id: Optional[str] = None, address: Optional[str] = None) -> ToolResult:
        """Search county assessor records for parcel data.

        Args:
            state: Two-letter state code
            county: County name
            parcel_id: Specific parcel number (optional)
            address: Street address to search (optional)

        Returns:
            ToolResult with ownership, assessed value, tax status
        """
        # Build search URL pattern - many counties use Tyler Technologies, Beacon, or custom
        # This is a research-grade stub that will be enhanced as we map county systems
        search_params = {"state": state, "county": county}
        if parcel_id:
            search_params["parcel_id"] = parcel_id
        if address:
            search_params["address"] = address

        # Log the attempt for research tracking
        logger.info(f"Assessor search: {state}/{county} - parcel={parcel_id}, addr={address}")

        # TODO: Implement actual county assessor scraping as we map systems
        # For now, return structured research note
        return ToolResult(
            success=True,
            data={
                "research_note": f"County assessor for {county}, {state} requires system mapping",
                "common_platforms": ["Tyler Technologies", "Beacon by Schneider", "qPublic.net", "custom GIS"],
                "next_step": f"Map {county} assessor URL and scraping pattern",
                "search_params": search_params,
            },
            source=f"county_assessor://{state}/{county}",
            confidence=0.3,
        )


class USGSTool(BaseTool):
    """USGS water data and geological surveys."""

    name = "usgs_water"
    rate_limit_per_minute = 100

    def get_water_data(self, latitude: float, longitude: float, radius_miles: float = 5.0) -> ToolResult:
        """Query USGS water data near coordinates.

        Uses USGS REST web services for groundwater and surface water data.
        """
        # USGS Water Services API - round coords to 4 decimals to avoid float precision issues
        delta = 0.1
        bBox = f"{round(longitude - delta, 4)},{round(latitude - delta, 4)},{round(longitude + delta, 4)},{round(latitude + delta, 4)}"
        params = {
            "format": "json",
            "bBox": bBox,
            "parameterCd": "72019",  # Groundwater level
            "siteStatus": "active",
        }

        result = self._safe_request("https://waterservices.usgs.gov/nwis/iv/", params=params)
        if result.success and result.data:
            result.source = f"usgs://water/lat={latitude}/lon={longitude}"
            time_series = result.data.get("value", {}).get("timeSeries", [])
            result.confidence = 0.8 if len(time_series) > 0 else 0.2
            if not time_series:
                result.data["note"] = "No active groundwater monitoring sites in this area"
        return result

    def get_aquifer_data(self, state: str, county: Optional[str] = None) -> ToolResult:
        """Get aquifer information from USGS National Water Information System."""
        url = "https://water.usgs.gov/ogw/aquifer/"
        return ToolResult(
            success=True,
            data={
                "research_note": f"Aquifer data for {state} available via USGS NAWQA",
                "url": "https://water.usgs.gov/nawqa/",
                "aquifer_maps": f"https://water.usgs.gov/ogw/aquifer/{state.lower()}/",
            },
            source="usgs://aquifer",
            confidence=0.5,
        )


class FEMAFloodTool(BaseTool):
    """FEMA flood map and disaster data."""

    name = "fema_flood"
    rate_limit_per_minute = 60

    def get_flood_zone(self, latitude: float, longitude: float) -> ToolResult:
        """Query FEMA flood map service for zone classification."""
        url = "https://msc.fema.gov/portal/download"
        # FEMA has a REST API for flood zone lookup
        api_url = f"https://api.nfip.stat.fema.gov/address-lookup?lat={latitude}&lon={longitude}"
        result = self._safe_request(api_url)
        if result.success:
            result.confidence = 0.8
            result.source = f"fema://flood/lat={latitude}/lon={longitude}"
        return result

    def get_disaster_history(self, state: str, county: Optional[str] = None) -> ToolResult:
        """Get FEMA disaster declarations for area."""
        url = "https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries"
        params = {"$filter": f"state eq '{state.upper()}'"}
        if county:
            params["$filter"] += f" and designatedArea eq '{county}'"
        return self._safe_request(url, params=params)


class CensusTool(BaseTool):
    """US Census Bureau demographic and economic data."""

    name = "census"
    rate_limit_per_minute = 100
    census_api_key: Optional[str] = None

    def get_demographics(self, county_fips: str) -> ToolResult:
        """Get ACS 5-year demographic estimates for county.

        Args:
            county_fips: Full FIPS code (state+county, e.g., '06037' for LA County)
        """
        url = f"https://api.census.gov/data/2022/acs/acs5"
        params = {
            "get": "NAME,B01003_001E,B19013_001E,B25064_001E",
            "for": f"county:{county_fips[2:]}",
            "in": f"state:{county_fips[:2]}",
        }
        if self.census_api_key:
            params["key"] = self.census_api_key

        result = self._safe_request(url, params=params)
        if result.success:
            result.confidence = 0.85
            result.source = f"census://acs5/{county_fips}"
        return result

    def get_population_projection(self, state_fips: str) -> ToolResult:
        """Get Census population projections."""
        return ToolResult(
            success=True,
            data={
                "source": "https://www.census.gov/programs-surveys/popproj.html",
                "note": "Census projections available via bulk download",
                "datasets": ["NP2017_T1", "NP2017_T2"],
            },
            source="census://projections",
            confidence=0.6,
        )


class BLMLandTool(BaseTool):
    """Bureau of Land Management land records and leases."""

    name = "blm_land"
    rate_limit_per_minute = 30

    def search_land_records(self, state: str, county: Optional[str] = None) -> ToolResult:
        """Search BLM General Land Office records."""
        url = "https://glorecords.blm.gov/search/"
        return ToolResult(
            success=True,
            data={
                "research_note": f"BLM GLO records for {state}",
                "url": "https://glorecords.blm.gov",
                "api": "BLM has SOAP API for GLO records - requires registration",
                "manual_url": f"https://glorecords.blm.gov/search?state={state}",
            },
            source="blm://glo",
            confidence=0.4,
        )

    def get_mineral_leases(self, state: str) -> ToolResult:
        """Get active mineral leases from BLM LR2000."""
        return ToolResult(
            success=True,
            data={
                "research_note": f"Mineral leases for {state}",
                "lr2000_url": "https://www.blm.gov/lr2000",
                "api_note": "LR2000 requires account for bulk data",
                "alternative": "State BLM offices have GIS layers for lease boundaries",
            },
            source="blm://lr2000",
            confidence=0.3,
        )


class ZillowTool(BaseTool):
    """Zillow property and market data."""

    name = "zillow"
    rate_limit_per_minute = 20
    zillow_api_key: Optional[str] = None

    def get_market_data(self, city: str, state: str) -> ToolResult:
        """Get Zillow market overview for area."""
        if not self.zillow_api_key:
            return ToolResult(
                success=True,
                data={
                    "research_note": f"Zillow data for {city}, {state}",
                    "api": "Zillow API requires partner account",
                    "alternatives": [
                        "Redfin Data Center (free CSV downloads)",
                        "Realtor.com data portal",
                        "Attom Data Solutions (paid)",
                    ],
                    "manual_url": f"https://www.zillow.com/{city.lower().replace(' ', '-')}-{state.lower()}/",
                },
                source="zillow://research",
                confidence=0.3,
            )
        # TODO: Implement actual Zillow API call with key
        return ToolResult(success=False, error="API key not configured for live calls", source="zillow")


class ResearchTool(BaseTool):
    """Web research tool for discovering new data sources and land intelligence."""

    name = "web_research"
    rate_limit_per_minute = 30

    def search_data_sources(self, topic: str, state: Optional[str] = None) -> ToolResult:
        """Research and catalog data sources for a given topic.

        Args:
            topic: Research topic (e.g., 'county assessor data Texas', 'water table depth Arizona')
            state: Optional state filter
        """
        query = topic
        if state:
            query += f" {state}"

        # Use Google search or DuckDuckGo to find sources
        # For now, return structured research guidance
        return ToolResult(
            success=True,
            data={
                "query": query,
                "research_directions": [
                    f"Search: '{query} GIS open data portal'",
                    f"Search: '{query} county assessor public records'",
                    f"Search: '{query} state BLM land records'",
                    f"Check: data.{state.lower()}.gov or equivalent state open data portal",
                ],
                "known_aggregators": [
                    "Regrid.com (nationwide parcel data)",
                    "LandWatch.com (listings + land data)",
                    "LoopNet.com (commercial land)",
                    "Costar/Attom (paid, comprehensive)",
                    "Point2Homes (international + US land)",
                ],
            },
            source="research://web",
            confidence=0.5,
        )

    def search_oil_water_data(self, state: str, county: Optional[str] = None) -> ToolResult:
        """Research oil, gas, water data sources for area."""
        return ToolResult(
            success=True,
            data={
                "oil_gas_sources": [
                    f"{state} Railroad Commission / Oil & Gas Division",
                    "FracFocus.org (hydraulic fracturing registry)",
                    "DrillingEdge.com (well data)",
                    "Enverus / DI Desktop (paid industry standard)",
                ],
                "water_sources": [
                    f"{state} Water Resources Department",
                    "USGS National Groundwater Monitoring Network",
                    "National Water Information System (NWIS)",
                    "WaterData.usgs.gov",
                ],
                "geological": [
                    f"{state} Geological Survey",
                    "USGS National Geologic Map Database",
                    "Macrostrat.org (stratigraphic data)",
                ],
            },
            source="research://oil_water",
            confidence=0.6,
        )


# Tool registry for agent wiring
TOOL_REGISTRY = {
    "county_assessor": CountyAssessorTool,
    "usgs_water": USGSTool,
    "fema_flood": FEMAFloodTool,
    "census": CensusTool,
    "blm_land": BLMLandTool,
    "zillow": ZillowTool,
    "web_research": ResearchTool,
}
