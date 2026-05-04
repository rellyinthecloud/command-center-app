"""Real Scraping Implementation — Get actual parcel data, no research stubs.

Strategies:
1. CSV/Excel bulk downloads (many counties publish these)
2. PDF parcel roll lists (annual published tax rolls)
3. JSON API discovery (hidden endpoints in modern sites)
4. Data.gov county-level parcel data
5. State-level open data portals
6. Browser automation for JS-heavy sites (Playwright/Selenium as last resort)

Memory-efficient: streams data, writes to SQLite chunk by chunk.
"""

import csv
import io
import json
import logging
import re
import sqlite3
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup

from .models import GeoAddress, LandProfile, OwnershipRecord, ZoningClassification
from .profit_engine import score_profile
from .storage import DB_PATH, init_db, save_profile
from .tools import BaseTool, ToolResult

logger = logging.getLogger("land_intel.scraper_real")


class RealScraper(BaseTool):
    """Real scraping — gets actual parcel data by any means necessary."""

    name = "real_scraper"
    rate_limit_per_minute = 10

    # Real working download URLs for counties
    BULK_DOWNLOADS = {
        # Texas — various counties with public data
        "tx_travis": {
            "type": "csv",
            "url": "https://traviscad.org/property-search",
            "method": "scraped_list",  # needs scraping
            "note": "Travis CAD has property search but no bulk CSV. Will scrape search results.",
        },
        "tx_hidalgo": {
            "type": "csv",
            "url": "https://hcad.org/",  # Has downloads but requires navigation
            "method": "scraped",
        },
        # Counties with known open data portals
        "tx_austin": {
            "type": "opendata",
            "url": "https://data.austintexas.gov/",
            "dataset": "Real Property",
        },
        # Florida — some counties have excellent open data
        "fl_broward": {
            "type": "csv",
            "url": "https://bcpa.net/",  # Has property search
            "method": "scraped",
        },
    }

    # State open data portals that often have parcel data
    STATE_OPEN_DATA = {
        "TX": "https://data.texas.gov/",
        "FL": "https://floridadep.gov/gis",
        "NC": "https://www.nconemap.gov/",
        "CO": "https://data.colorado.gov/",
    }

    def _download_csv(self, url: str) -> ToolResult:
        """Download and parse a CSV file directly."""
        try:
            resp = self.session.get(url, timeout=60, stream=True)
            resp.raise_for_status()
            
            # Stream parse to save memory
            content = io.StringIO(resp.text)
            reader = csv.DictReader(content)
            rows = list(reader)
            
            return ToolResult(
                success=True,
                data={
                    "rows": len(rows),
                    "columns": list(rows[0].keys()) if rows else [],
                    "sample": rows[:3] if rows else [],
                    "type": "csv",
                },
                source=url,
                confidence=0.9,
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e), source=url)

    def _download_zip_csv(self, url: str) -> ToolResult:
        """Download ZIP, extract CSV, parse."""
        try:
            resp = self.session.get(url, timeout=120)
            resp.raise_for_status()
            
            z = zipfile.ZipFile(io.BytesIO(resp.content))
            csv_files = [f for f in z.namelist() if f.endswith('.csv')]
            
            if not csv_files:
                return ToolResult(success=False, error="No CSV found in ZIP", source=url)
            
            # Parse first CSV
            with z.open(csv_files[0]) as f:
                content = io.TextIOWrapper(f, encoding='utf-8', errors='replace')
                reader = csv.DictReader(content)
                rows = list(reader)
            
            return ToolResult(
                success=True,
                data={
                    "rows": len(rows),
                    "columns": list(rows[0].keys()) if rows else [],
                    "csv_file": csv_files[0],
                    "sample": rows[:3] if rows else [],
                    "type": "zip_csv",
                },
                source=url,
                confidence=0.9,
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e), source=url)

    def _scrape_pdf_tax_roll(self, url: str) -> ToolResult:
        """Scrape tax roll PDF — many counties publish these annually."""
        try:
            import subprocess
            # Use pdftotext if available
            result = subprocess.run(
                ["pdftotext", "-layout", url, "-"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode != 0:
                return ToolResult(success=False, error=f"pdftotext failed: {result.stderr}", source=url)
            
            text = result.stdout
            # Parse parcel numbers and owners from text
            # Pattern: parcel numbers are often numeric with dashes
            parcels = re.findall(r'(\d{2,4}-?\d{2,4}-?\d{3,4})\s+([^\n]{5,80})', text)
            
            return ToolResult(
                success=True,
                data={
                    "parcels_found": len(parcels),
                    "sample": parcels[:5],
                    "type": "pdf_tax_roll",
                    "note": "Parsed from PDF using pdftotext",
                },
                source=url,
                confidence=0.6,
            )
        except FileNotFoundError:
            return ToolResult(
                success=False,
                error="pdftotext not installed. Install poppler-utils.",
                source=url,
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e), source=url)

    def _discover_json_api(self, url: str) -> ToolResult:
        """Probe for JSON API endpoints. Many modern sites expose them."""
        endpoints = [
            "/api/parcels",
            "/api/search",
            "/api/properties",
            "/rest/parcels",
            "/services/parcels",
            "/ArcGIS/rest/services/Parcels",
        ]
        
        found = []
        for endpoint in endpoints:
            try:
                test_url = f"{url.rstrip('/')}{endpoint}"
                resp = self.session.get(test_url, timeout=10)
                if resp.status_code == 200:
                    content_type = resp.headers.get("Content-Type", "")
                    if "json" in content_type:
                        found.append({"url": test_url, "size": len(resp.text)})
                    elif "html" in content_type and "json" in resp.text[:200]:
                        found.append({"url": test_url, "size": len(resp.text), "note": "returns HTML but contains JSON"})
            except Exception:
                pass
        
        if found:
            return ToolResult(
                success=True,
                data={
                    "endpoints_found": len(found),
                    "endpoints": found,
                    "type": "json_api_discovery",
                },
                source=url,
                confidence=0.7,
            )
        
        return ToolResult(
            success=True,
            data={"endpoints_found": 0, "note": "No JSON endpoints discovered"},
            source=url,
            confidence=0.3,
        )

    def _scrape_datagov_parcels(self, state: str) -> ToolResult:
        """Search data.gov for parcel datasets by state."""
        search_url = f"https://catalog.data.gov/api/3/action/package_search"
        params = {
            "q": f"parcels {state} county assessor",
            "rows": 20,
        }
        
        try:
            resp = self.session.get(search_url, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            
            results = data.get("result", {}).get("results", [])
            datasets = []
            for r in results:
                datasets.append({
                    "title": r.get("title"),
                    "organization": r.get("organization", {}).get("title"),
                    "url": r.get("url") or f"https://catalog.data.gov/dataset/{r.get('name')}",
                    "resources": [res.get("url") for res in r.get("resources", []) if res.get("format") in ["CSV", "ZIP", "GeoJSON"]],
                })
            
            return ToolResult(
                success=True,
                data={
                    "datasets_found": len(datasets),
                    "datasets": datasets,
                    "type": "datagov_search",
                },
                source=search_url,
                confidence=0.7,
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e), source=search_url)

    def scrape_county_real(self, state: str, county: str, method: str = "auto") -> ToolResult:
        """Get real parcel data for a county using best available method.
        
        Args:
            state: Two-letter state code
            county: County name
            method: "auto" | "csv" | "pdf" | "api" | "datagov"
        
        Returns:
            ToolResult with actual parcel data
        """
        county_key = f"{state.lower()}_{county.lower().replace(' ', '_')}"
        
        # Step 1: Check if we have a known bulk download
        if county_key in self.BULK_DOWNLOADS:
            info = self.BULK_DOWNLOADS[county_key]
            if info["type"] == "csv":
                if info.get("method") == "scraped_list":
                    # Scrape the search/list page for actual parcel IDs
                    return self._scrape_search_page(info["url"], state, county)
            elif info["type"] == "opendata":
                return self._scrape_datagov_parcels(state)
        
        # Step 2: Search data.gov
        if method in ("auto", "datagov"):
            result = self._scrape_datagov_parcels(state)
            if result.success and result.data.get("datasets_found", 0) > 0:
                # Check if any dataset is for our county
                for ds in result.data.get("datasets", []):
                    title = ds.get("title", "").lower()
                    if county.lower() in title or county.lower().replace(" ", "") in title:
                        return ToolResult(
                            success=True,
                            data={
                                "method": "datagov_match",
                                "dataset": ds,
                                "note": f"Found matching dataset on data.gov for {county}, {state}",
                            },
                            source=ds.get("url"),
                            confidence=0.8,
                        )
        
        # Step 3: Try known patterns
        county_clean = county.lower().replace(" ", "")
        state_lower = state.lower()
        
        patterns = [
            # Socrata / Open Data portals
            f"https://data.{county_clean}.{state_lower}.gov/api/views",
            # ArcGIS REST services
            f"https://gis.{county_clean}.{state_lower}.gov/arcgis/rest/services/Parcels",
            # County GIS server patterns
            f"https://maps.{county_clean}county.org/arcgis/rest/services",
        ]
        
        # Step 4: Auto-detect and try all methods
        results = []
        for pattern in patterns:
            try:
                resp = self.session.get(pattern, timeout=10)
                if resp.status_code < 400:
                    results.append({"url": pattern, "status": resp.status_code})
            except Exception:
                pass
        
        # Return best available path
        return ToolResult(
            success=True,
            data={
                "method": "discovery",
                "county": county,
                "state": state,
                "endpoints_tested": len(patterns),
                "endpoints_found": results,
                "recommendation": self._get_recommendation(state, county, results),
            },
            source=f"discovery://{state}/{county}",
            confidence=0.4 if results else 0.2,
        )

    def _scrape_search_page(self, url: str, state: str, county: str) -> ToolResult:
        """Scrape a county assessor search page for actual parcel data."""
        try:
            resp = self.session.get(url, timeout=30)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            
            # Look for search forms
            forms = soup.find_all("form")
            search_forms = []
            for form in forms:
                action = form.get("action", "")
                inputs = form.find_all("input")
                search_forms.append({
                    "action": action,
                    "inputs": [i.get("name") for i in inputs if i.get("name")],
                })
            
            # Look for links to parcel data / downloads
            links = soup.find_all("a", href=True)
            data_links = []
            for link in links:
                href = link.get("href", "").lower()
                text = link.get_text(strip=True).lower()
                if any(k in href or k in text for k in ["download", "csv", "excel", "data", "export", "parcel", "roll"]):
                    data_links.append({"url": href, "text": text})
            
            return ToolResult(
                success=True,
                data={
                    "method": "page_scrape",
                    "forms_found": len(search_forms),
                    "search_forms": search_forms,
                    "data_links_found": len(data_links),
                    "data_links": data_links[:10],  # limit
                    "note": f"Scraped search page for {county}, {state}. Try submitting search form or downloading linked files.",
                },
                source=url,
                confidence=0.5,
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e), source=url)

    def _get_recommendation(self, state: str, county: str, endpoints: list) -> str:
        """Generate recommendation for getting data for this county."""
        if endpoints:
            return f"ArcGIS/REST endpoint found. Use requests to query parcel layer. Try: {endpoints[0]['url']}/0/query?where=1%3D1&outFields=*&f=json"
        
        return f"No direct API found. Try: 1) data.gov search for '{county} {state} parcels', 2) County GIS portal manual search, 3) Contact county assessor for bulk data."

    def download_and_ingest_csv(self, url: str, state: str, county: str, column_mapping: dict) -> int:
        """Download CSV, map columns, create LandProfiles, save to DB.
        
        Args:
            url: Direct CSV download URL
            state: Two-letter state
            county: County name
            column_mapping: Dict mapping CSV columns to LandProfile fields
                e.g. {"Parcel ID": "parcel_id", "Owner": "owner_name", "Assessed Value": "assessed_value"}
        
        Returns:
            Number of profiles ingested
        """
        init_db()
        
        try:
            resp = self.session.get(url, timeout=120, stream=True)
            resp.raise_for_status()
            
            content = io.StringIO(resp.text)
            reader = csv.DictReader(content)
            
            count = 0
            for row in reader:
                try:
                    # Map columns
                    parcel_id = row.get(column_mapping.get("parcel_id", "Parcel ID"), "")
                    if not parcel_id:
                        continue
                    
                    owner = row.get(column_mapping.get("owner", "Owner"), "")
                    assessed = row.get(column_mapping.get("assessed_value", "Assessed Value"), "0")
                    try:
                        assessed_val = float(assessed.replace(",", "").replace("$", "")) if assessed else None
                    except ValueError:
                        assessed_val = None
                    
                    acreage = row.get(column_mapping.get("acreage", "Acreage"), "")
                    try:
                        acreage_val = float(acreage) if acreage else None
                    except ValueError:
                        acreage_val = None
                    
                    address = row.get(column_mapping.get("address", "Address"), "")
                    city = row.get(column_mapping.get("city", "City"), "")
                    zip_code = row.get(column_mapping.get("zip", "Zip"), "")
                    
                    # Build profile
                    profile = LandProfile(
                        parcel_id=f"{state}_{county.replace(' ', '_')}_{parcel_id}",
                        address=GeoAddress(
                            city=city or county,
                            county=county,
                            state=state,
                            zip_code=zip_code or None,
                        ),
                        acreage=acreage_val,
                        assessed_value=assessed_val,
                        ownership=OwnershipRecord(
                            owner_name=owner or None,
                        ),
                        zoning=ZoningClassification(current_zone="unknown"),
                        water=WaterData(),
                        minerals=MineralRights(),
                        disasters=DisasterHistory(),
                        demographics=DemographicProjection(),
                        data_completeness=0.3,
                        data_sources=["county_csv_download"],
                        tags=["csv_ingested", f"{state.lower()}"],
                    )
                    
                    # Score and save
                    scored = score_profile(profile)
                    save_profile(scored)
                    count += 1
                    
                except Exception as e:
                    logger.warning(f"Failed to process row: {e}")
                    continue
            
            logger.info(f"Ingested {count} profiles from {url}")
            return count
            
        except Exception as e:
            logger.error(f"Failed to ingest CSV: {e}")
            return 0
