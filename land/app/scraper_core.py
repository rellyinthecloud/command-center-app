"""Core scraping with anti-bot protection and multiple strategies.

Handles: User-Agent rotation, delays, retries, session management.
Falls through strategies: API → CSV → JSON → HTML → PDF
"""

import json
import logging
import random
import time
from datetime import datetime
from typing import Optional

import requests
from bs4 import BeautifulSoup

from .models import GeoAddress, LandProfile, OwnershipRecord
from .profit_engine import score_profile
from .storage import init_db, save_profile
from .tools import BaseTool, ToolResult

logger = logging.getLogger("land_intel.scraper_core")


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
]


class SmartScraper(BaseTool):
    """Intelligent scraper with anti-bot, retries, and strategy fallback."""

    name = "smart_scraper"
    rate_limit_per_minute = 30
    min_delay = 0.5
    max_delay = 3.0

    def __init__(self):
        super().__init__()
        self.session.headers.update({
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
        })
        self._rotate_ua()

    def _rotate_ua(self):
        """Rotate User-Agent."""
        self.session.headers["User-Agent"] = random.choice(USER_AGENTS)

    def _delay(self):
        """Random delay between requests."""
        time.sleep(random.uniform(self.min_delay, self.max_delay))

    def _safe_request(self, url: str, method: str = "GET", **kwargs) -> ToolResult:
        """Request with retries, delays, and UA rotation."""
        for attempt in range(3):
            try:
                self._rotate_ua()
                self._delay()
                
                resp = self.session.request(method, url, timeout=self.timeout, **kwargs)
                
                if resp.status_code == 403:
                    logger.warning(f"403 on attempt {attempt + 1}, retrying with delay...")
                    time.sleep(5 + attempt * 5)
                    continue
                
                resp.raise_for_status()
                
                data = None
                content_type = resp.headers.get("Content-Type", "").lower()
                if "application/json" in content_type:
                    data = resp.json()
                elif "text/csv" in content_type:
                    data = {"raw_csv": resp.text}
                elif "text/html" in content_type:
                    data = {"raw_html": resp.text[:50000]}  # limit size
                else:
                    data = {"raw": resp.text[:10000]}
                
                return ToolResult(success=True, data=data, source=url, confidence=1.0)
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 403 and attempt < 2:
                    continue
                return ToolResult(success=False, error=f"HTTP {e.response.status_code}", source=url)
            except Exception as e:
                if attempt < 2:
                    continue
                return ToolResult(success=False, error=str(e), source=url)
        
        return ToolResult(success=False, error="Max retries exceeded", source=url)

    def probe(self, url: str) -> ToolResult:
        """Probe a URL — check what's available without heavy scraping."""
        result = self._safe_request(url)
        if not result.success:
            return result
        
        # Analyze what we got
        analysis = {"url": url, "content_type": None}
        
        if result.data.get("raw_html"):
            html = result.data["raw_html"]
            soup = BeautifulSoup(html, "html.parser")
            
            # Check for ArcGIS references
            has_arcgis = "arcgis" in html.lower()
            
            # Check for search forms
            forms = soup.find_all("form")
            search_forms = []
            for f in forms:
                action = f.get("action", "")
                inputs = [i.get("name") for i in f.find_all("input") if i.get("name")]
                search_forms.append({"action": action, "inputs": inputs})
            
            # Check for download links
            links = soup.find_all("a", href=True)
            downloads = []
            for l in links:
                href = l.get("href", "").lower()
                text = l.get_text(strip=True).lower()
                if any(k in href or k in text for k in ["download", ".csv", ".xls", ".zip", "export", "data"]):
                    downloads.append({"href": l.get("href"), "text": l.get_text(strip=True)})
            
            # Check for iframes (embedded maps)
            iframes = [i.get("src") for i in soup.find_all("iframe") if i.get("src")]
            
            analysis = {
                "url": url,
                "content_type": "html",
                "has_arcgis": has_arcgis,
                "forms": len(search_forms),
                "search_forms": search_forms,
                "download_links": downloads[:10],
                "iframes": iframes[:5],
                "title": soup.title.get_text(strip=True) if soup.title else None,
            }
        
        elif result.data.get("raw_csv"):
            analysis = {
                "url": url,
                "content_type": "csv",
                "size": len(result.data["raw_csv"]),
            }
        
        elif isinstance(result.data, dict) and not result.data.get("raw"):
            analysis = {
                "url": url,
                "content_type": "json_api",
                "keys": list(result.data.keys())[:20],
            }
        
        return ToolResult(
            success=True,
            data=analysis,
            source=url,
            confidence=0.8,
        )

    def scrape_arcgis_layer(self, service_url: str, layer_id: int = 0, max_records: int = 1000) -> ToolResult:
        """Scrape an ArcGIS REST layer with proper pagination."""
        # Get count first
        count_url = f"{service_url.rstrip('/')}/{layer_id}/query"
        count_result = self._safe_request(count_url, params={
            "where": "1=1",
            "returnCountOnly": "true",
            "f": "json",
        })
        
        if not count_result.success:
            return count_result
        
        total = count_result.data.get("count", 0)
        logger.info(f"ArcGIS layer has {total} records")
        
        if total == 0:
            return ToolResult(success=False, error="No records in layer", source=service_url)
        
        # Query in batches
        all_features = []
        offset = 0
        batch_size = min(1000, max_records)
        
        while offset < min(total, max_records):
            query_result = self._safe_request(count_url, params={
                "where": "1=1",
                "outFields": "*",
                "returnGeometry": "true",
                "outSR": "4326",
                "f": "json",
                "resultOffset": offset,
                "resultRecordCount": batch_size,
            })
            
            if not query_result.success:
                break
            
            features = query_result.data.get("features", [])
            if not features:
                break
            
            all_features.extend(features)
            offset += len(features)
            logger.info(f"Fetched {len(all_features)}/{min(total, max_records)} features...")
        
        return ToolResult(
            success=True,
            data={
                "total": total,
                "fetched": len(all_features),
                "features": all_features[:10],  # Return sample
                "has_more": len(all_features) < total,
            },
            source=service_url,
            confidence=0.9 if all_features else 0.3,
        )
