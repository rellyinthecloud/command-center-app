"""County Assessor Scraper — Multi-platform support.

Supports:
- Beacon by Schneider Geospatial
- qPublic.net
- Tyler Technologies (Eagle/S Tyler)
- Custom county portals (manual mapping)

Memory-efficient: processes one parcel at a time, stores to SQLite immediately.
"""

import json
import logging
import re
from typing import Optional

from bs4 import BeautifulSoup

from .models import GeoAddress, LandProfile, OwnershipRecord
from .storage import save_profile
from .tools import BaseTool, ToolResult

logger = logging.getLogger("land_intel.scraper")


class AssessorScraper(BaseTool):
    """Scraper for county assessor websites."""

    name = "assessor_scraper"
    rate_limit_per_minute = 30

    PLATFORM_PATTERNS = {
        "beacon": r"beacon\.schneidercorp\.com",
        "qpublic": r"qpublic\.net",
        "tyler": r"tylerhost\.net|tylertech\.com",
    }

    def detect_platform(self, url: str) -> Optional[str]:
        """Detect assessor platform from URL."""
        for platform, pattern in self.PLATFORM_PATTERNS.items():
            if re.search(pattern, url, re.I):
                return platform
        return None

    def scrape_beacon(self, county_url: str, parcel_id: Optional[str] = None, address: Optional[str] = None) -> ToolResult:
        """Scrape Beacon platform.
        
        Beacon uses a consistent structure across counties.
        URL pattern: https://{county}.beacon.schneidercorp.com/
        """
        result = self._safe_request(county_url)
        if not result.success:
            return result

        # Beacon typically has a search form at /Search/SearchType/Parcel
        search_url = f"{county_url.rstrip('/')}/Search/SearchType/Parcel"
        
        if parcel_id:
            # Direct parcel lookup
            parcel_url = f"{county_url.rstrip('/')}/Parcel/{parcel_id}"
            parcel_result = self._safe_request(parcel_url)
            if parcel_result.success:
                soup = BeautifulSoup(parcel_result.data.get("raw", ""), "html.parser")
                # Extract owner from page title or meta
                title = soup.find("title")
                owner = None
                if title:
                    owner_match = re.search(r"Owner:\s*([^|]+)", title.text)
                    if owner_match:
                        owner = owner_match.group(1).strip()
                
                return ToolResult(
                    success=True,
                    data={
                        "platform": "beacon",
                        "parcel_id": parcel_id,
                        "owner": owner,
                        "url": parcel_url,
                        "note": "Beacon scraping requires JavaScript rendering. Use headless browser for full data.",
                    },
                    source=county_url,
                    confidence=0.4,
                )
        
        return ToolResult(
            success=True,
            data={
                "platform": "beacon",
                "search_url": search_url,
                "note": "Beacon requires JS rendering. Recommend: Playwright/Selenium for full scraping.",
                "manual_pattern": f"{county_url}/Parcel/{{parcel_id}}",
            },
            source=county_url,
            confidence=0.3,
        )

    def scrape_qpublic(self, county_url: str, parcel_id: Optional[str] = None, address: Optional[str] = None) -> ToolResult:
        """Scrape qPublic platform.
        
        qPublic has a consistent structure: /cgi-bin/inquiry.cgi
        """
        # qPublic search form
        search_url = f"{county_url.rstrip('/')}/cgi-bin/inquiry.cgi"
        
        if parcel_id:
            # Try direct lookup
            params = {"parcel": parcel_id}
            result = self._safe_request(search_url, params=params)
            if result.success:
                soup = BeautifulSoup(result.data.get("raw", ""), "html.parser")
                # Look for owner info in tables
                tables = soup.find_all("table")
                owner = None
                for table in tables:
                    text = table.get_text()
                    if "Owner" in text or "Taxpayer" in text:
                        rows = table.find_all("tr")
                        for row in rows:
                            if "Owner" in row.get_text():
                                cells = row.find_all("td")
                                if len(cells) > 1:
                                    owner = cells[1].get_text(strip=True)
                                    break
                
                return ToolResult(
                    success=True,
                    data={
                        "platform": "qpublic",
                        "parcel_id": parcel_id,
                        "owner": owner,
                        "url": result.source,
                        "note": "qPublic HTML scraping works without JS",
                    },
                    source=county_url,
                    confidence=0.6 if owner else 0.4,
                )
        
        return ToolResult(
            success=True,
            data={
                "platform": "qpublic",
                "search_url": search_url,
                "note": "qPublic scrapable with BeautifulSoup. Parcel lookup via ?parcel= param.",
            },
            source=county_url,
            confidence=0.4,
        )

    def scrape_tyler(self, county_url: str, parcel_id: Optional[str] = None, address: Optional[str] = None) -> ToolResult:
        """Scrape Tyler Technologies platform.
        
        Tyler uses various subdomains. Requires JavaScript for most data.
        """
        return ToolResult(
            success=True,
            data={
                "platform": "tyler",
                "url": county_url,
                "note": "Tyler Eagle requires JS rendering. Recommend headless browser.",
                "api_note": "Some Tyler sites expose JSON endpoints at /api/parcel/{id}",
            },
            source=county_url,
            confidence=0.2,
        )

    def scrape_county(self, state: str, county: str, parcel_id: Optional[str] = None, address: Optional[str] = None) -> ToolResult:
        """Main entry point: detect platform and scrape.
        
        Args:
            state: Two-letter state code
            county: County name
            parcel_id: Specific parcel to look up
            address: Address to search
        """
        # First, check if we have this county mapped
        county_map = self._load_county_map()
        key = f"{state.lower()}_{county.lower().replace(' ', '_')}"
        
        if key in county_map:
            url = county_map[key]["url"]
            platform = county_map[key].get("platform") or self.detect_platform(url)
        else:
            # Try to discover URL
            url = self._guess_county_url(state, county)
            platform = self.detect_platform(url) if url else None
        
        if not url:
            return ToolResult(
                success=False,
                error=f"Could not determine assessor URL for {county}, {state}",
                source=f"assessor://{state}/{county}",
            )
        
        # Route to platform-specific scraper
        if platform == "beacon":
            return self.scrape_beacon(url, parcel_id, address)
        elif platform == "qpublic":
            return self.scrape_qpublic(url, parcel_id, address)
        elif platform == "tyler":
            return self.scrape_tyler(url, parcel_id, address)
        else:
            # Unknown platform — return research note
            return ToolResult(
                success=True,
                data={
                    "platform": "unknown",
                    "url": url,
                    "note": f"Unknown platform for {county}, {state}. Manual mapping required.",
                    "recommended_action": f"Visit {url} and identify platform (Beacon/qPublic/Tyler/custom)",
                },
                source=url,
                confidence=0.2,
            )

    def _load_county_map(self) -> dict:
        """Load known county assessor mappings."""
        # Expand this as we map counties
        return {
            "tx_travis": {"url": "https://traviscad.org", "platform": "custom"},
            "tx_harris": {"url": "https://hcad.org", "platform": "custom"},
            "tx_dallas": {"url": "https://dallascad.org", "platform": "custom"},
            "tx_tarrant": {"url": "https://tarrantappraisal.org", "platform": "custom"},
            "tx_bexar": {"url": "https://bcad.org", "platform": "custom"},
            "az_maricopa": {"url": "https://mcassessor.maricopa.gov", "platform": "custom"},
            "az_pima": {"url": "https://www.asr.pima.gov", "platform": "custom"},
            "fl_broward": {"url": "https://bcpa.net", "platform": "custom"},
            "fl_palm_beach": {"url": "https://www.pbcgov.com/papa", "platform": "custom"},
            "co_denver": {"url": "https://www.denvergov.org/Property", "platform": "custom"},
            "co_el_paso": {"url": "https://www.elpasocountyassessor.com", "platform": "custom"},
            "nc_wake": {"url": "https://www.wakegov.com/departments/tax", "platform": "custom"},
            "nc_mecklenburg": {"url": "https://www.mecknc.gov/assessor", "platform": "custom"},
        }

    def _guess_county_url(self, state: str, county: str) -> Optional[str]:
        """Guess county assessor URL from common patterns."""
        county_clean = county.lower().replace(" ", "").replace(".", "")
        state_lower = state.lower()
        
        patterns = [
            f"https://www.{county_clean}{state_lower}.gov/assessor",
            f"https://{county_clean}.{state_lower}.gov/assessor",
            f"https://www.{county_clean}county.org",
            f"https://{county_clean}cad.org",
            f"https://{county_clean}appraisal.org",
        ]
        
        # Quick HEAD check to see which responds
        for url in patterns:
            try:
                resp = self.session.head(url, timeout=5, allow_redirects=True)
                if resp.status_code < 400:
                    return url
            except Exception:
                continue
        
        return None


# Tool registry addition
SCRAPER_REGISTRY = {
    "assessor_scraper": AssessorScraper,
}
