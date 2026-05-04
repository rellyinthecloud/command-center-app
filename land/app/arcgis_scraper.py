"""ArcGIS REST Scraper — The dominant platform for county parcel GIS.

Most modern counties use Esri ArcGIS for parcel maps. The REST API is usually
exposed at: https://{host}/arcgis/rest/services/{folder}/MapServer/{layer}/query

This scraper queries parcels in batches and converts them to LandProfiles.
"""

import json
import logging
import math
import sqlite3
from datetime import datetime
from typing import Optional

import requests

from .models import GeoAddress, LandProfile, OwnershipRecord, ZoningClassification, WaterData, MineralRights, DisasterHistory, DemographicProjection
from .profit_engine import score_profile
from .storage import init_db, save_profile
from .tools import BaseTool, ToolResult

logger = logging.getLogger("land_intel.arcgis")


class ArcGISScraper(BaseTool):
    """Scrape parcel data from ArcGIS REST services."""

    name = "arcgis_scraper"
    rate_limit_per_minute = 60

    # Known ArcGIS endpoints for counties (add more as discovered)
    KNOWN_SERVICES = {
        # Format: county_key -> {url, layer_id, parcel_field, owner_field, value_field}
        "nc_wake": {
            "url": "https://maps.wakegov.com/arcgis/rest/services/Property/Parcels/MapServer",
            "layer_id": 0,
            "fields": {
                "parcel_id": "PIN_NUM",
                "owner": "OWNER",
                "address": "ADDR1",
                "city": "ADDR2",
                "zip": "ADDR3",
                "value": "TOTAL_VALUE_ASSD",
                "acreage": "DEED_ACRES",
            },
        },
        "fl_hillsborough": {
            "url": "https://gis.hcpafl.org/arcgis/rest/services/HCPA_Parcels/MapServer",
            "layer_id": 0,
            "fields": {
                "parcel_id": "STRAP",
                "owner": "OWNER_NAME",
                "address": "SITE_ADDR",
                "city": "SITE_CITY",
                "zip": "SITE_ZIP",
                "value": "JUST_VAL",
                "acreage": "ACRES",
            },
        },
        "tx_dallas_city": {
            "url": "https://gis.dallascityhall.com/arcgis/rest/services/Parcels/MapServer",
            "layer_id": 0,
            "fields": {
                "parcel_id": "PARCEL_ID",
                "owner": "OWNER_NAME",
                "address": "SITUS_ADDR",
                "city": "SITUS_CITY",
                "zip": "SITUS_ZIP",
                "value": "LAND_VAL",
                "acreage": "ACRES",
            },
        },
    }

    def _query_layer(self, service_url: str, layer_id: int, where: str = "1=1", out_fields: str = "*", 
                     result_offset: int = 0, result_record_count: int = 1000) -> dict:
        """Query an ArcGIS REST layer."""
        query_url = f"{service_url.rstrip('/')}/{layer_id}/query"
        params = {
            "where": where,
            "outFields": out_fields,
            "returnGeometry": "true",
            "outSR": "4326",  # WGS84
            "f": "json",
            "resultOffset": result_offset,
            "resultRecordCount": result_record_count,
        }
        
        try:
            resp = self.session.get(query_url, params=params, timeout=60)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"ArcGIS query failed: {e}")
            return {"error": str(e)}

    def get_feature_count(self, service_url: str, layer_id: int) -> int:
        """Get total feature count for a layer."""
        query_url = f"{service_url.rstrip('/')}/{layer_id}/query"
        params = {
            "where": "1=1",
            "returnCountOnly": "true",
            "f": "json",
        }
        try:
            resp = self.session.get(query_url, params=params, timeout=30)
            data = resp.json()
            return data.get("count", 0)
        except Exception as e:
            logger.error(f"Failed to get count: {e}")
            return 0

    def scrape_parcels(self, state: str, county: str, max_parcels: int = 1000) -> ToolResult:
        """Scrape parcel data for a county using ArcGIS REST.
        
        Args:
            state: Two-letter state code
            county: County name
            max_parcels: Max parcels to fetch (default 1000 for testing)
        
        Returns:
            ToolResult with count of parcels ingested
        """
        county_key = f"{state.lower()}_{county.lower().replace(' ', '_')}"
        
        # Check if we have this county mapped
        if county_key not in self.KNOWN_SERVICES:
            return ToolResult(
                success=False,
                error=f"County {county}, {state} not in ArcGIS mapping. Use discover_service first.",
                source=f"arcgis://{state}/{county}",
            )
        
        service = self.KNOWN_SERVICES[county_key]
        service_url = service["url"]
        layer_id = service["layer_id"]
        fields = service["fields"]
        
        # Get total count
        total_count = self.get_feature_count(service_url, layer_id)
        logger.info(f"{county}, {state}: {total_count} total parcels")
        
        if total_count == 0:
            return ToolResult(
                success=False,
                error="No parcels found or service unreachable",
                source=service_url,
            )
        
        # Fetch in batches
        batch_size = 1000
        ingested = 0
        offset = 0
        
        init_db()
        
        while offset < min(total_count, max_parcels):
            data = self._query_layer(
                service_url, layer_id,
                out_fields=",".join(fields.values()),
                result_offset=offset,
                result_record_count=batch_size,
            )
            
            if "error" in data:
                logger.error(f"Batch failed at offset {offset}: {data['error']}")
                break
            
            features = data.get("features", [])
            if not features:
                break
            
            for feature in features:
                try:
                    attrs = feature.get("attributes", {})
                    geom = feature.get("geometry", {})
                    
                    # Extract fields using mapping
                    parcel_id = str(attrs.get(fields.get("parcel_id", "PIN"), ""))
                    if not parcel_id:
                        continue
                    
                    owner = attrs.get(fields.get("owner", "OWNER"), "")
                    address = attrs.get(fields.get("address", "SITE_ADDRESS"), "")
                    city = attrs.get(fields.get("city", "SITE_CITY"), county)
                    zip_code = str(attrs.get(fields.get("zip", "SITE_ZIP"), ""))
                    
                    value = attrs.get(fields.get("value", "LAND_VAL"), 0)
                    try:
                        value = float(value) if value else None
                    except (ValueError, TypeError):
                        value = None
                    
                    acreage = attrs.get(fields.get("acreage", "SHAPE_Area"), 0)
                    try:
                        # Area often in square feet, convert to acres
                        acreage = float(acreage) / 43560 if acreage else None
                    except (ValueError, TypeError):
                        acreage = None
                    
                    # Geometry - calculate centroid from polygon rings
                    lat = None
                    lon = None
                    if geom:
                        rings = geom.get("rings", [])
                        if rings and len(rings[0]) > 0:
                            # Calculate centroid from first ring
                            ring = rings[0]
                            x_sum = sum(p[0] for p in ring)
                            y_sum = sum(p[1] for p in ring)
                            lon = x_sum / len(ring)
                            lat = y_sum / len(ring)
                    
                    # Build profile
                    profile = LandProfile(
                        parcel_id=f"{state}_{county.replace(' ', '_')}_{parcel_id}",
                        address=GeoAddress(
                            street=address or None,
                            city=city,
                            county=county,
                            state=state,
                            zip_code=zip_code or None,
                            latitude=lat,
                            longitude=lon,
                        ),
                        acreage=acreage,
                        assessed_value=value,
                        ownership=OwnershipRecord(owner_name=owner or None),
                        zoning=ZoningClassification(current_zone="unknown"),
                        water=WaterData(),
                        minerals=MineralRights(),
                        disasters=DisasterHistory(),
                        demographics=DemographicProjection(),
                        data_completeness=0.35,
                        data_sources=["arcgis_rest"],
                        tags=["arcgis", f"{state.lower()}"],
                    )
                    
                    # Score and save
                    scored = score_profile(profile)
                    save_profile(scored)
                    ingested += 1
                    
                except Exception as e:
                    logger.warning(f"Failed to process feature: {e}")
                    continue
            
            offset += len(features)
            logger.info(f"Ingested {ingested}/{min(total_count, max_parcels)} parcels...")
        
        return ToolResult(
            success=True,
            data={
                "county": county,
                "state": state,
                "total_available": total_count,
                "ingested": ingested,
                "method": "arcgis_rest",
            },
            source=service_url,
            confidence=0.85 if ingested > 0 else 0.3,
        )

    def discover_service(self, state: str, county: str) -> ToolResult:
        """Discover ArcGIS REST services for a county.
        
        Tries common URL patterns for county GIS servers.
        """
        county_clean = county.lower().replace(" ", "").replace(".", "")
        state_lower = state.lower()
        
        patterns = [
            f"https://gis.{county_clean}.{state_lower}.gov/arcgis/rest/services",
            f"https://maps.{county_clean}.{state_lower}.gov/arcgis/rest/services",
            f"https://{county_clean}.{state_lower}.gov/arcgis/rest/services",
            f"https://gis.{county_clean}county.org/arcgis/rest/services",
            f"https://maps.{county_clean}county.com/arcgis/rest/services",
            f"https://gis.{county_clean}county.gov/arcgis/rest/services",
        ]
        
        found = []
        for pattern in patterns:
            try:
                resp = self.session.get(pattern, timeout=10)
                if resp.status_code == 200:
                    # Check if it's actually an ArcGIS REST directory
                    if "services" in resp.text.lower() or "rest" in resp.text.lower():
                        found.append({"url": pattern, "status": resp.status_code})
            except Exception:
                pass
        
        if found:
            return ToolResult(
                success=True,
                data={
                    "county": county,
                    "state": state,
                    "services_found": len(found),
                    "urls": found,
                    "note": f"Found ArcGIS services for {county}, {state}. Use the URL to find parcel layers.",
                },
                source=f"discovery://{state}/{county}",
                confidence=0.7,
            )
        
        return ToolResult(
            success=True,
            data={
                "county": county,
                "state": state,
                "services_found": 0,
                "note": f"No ArcGIS services found for {county}, {state}. Try manual search or contact county GIS department.",
            },
            source=f"discovery://{state}/{county}",
            confidence=0.2,
        )
