#!/usr/bin/env python3
"""Nightly Land Intelligence Pipeline — Ingestion + Scoring."""

import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(name)s | %(levelname)s | %(message)s")
logger = logging.getLogger("land_intel.nightly")

# Add app to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models import DemographicProjection, DisasterHistory, GeoAddress, LandProfile, OwnershipRecord, WaterData, ZoningClassification
from app.profit_engine import score_profile
from app.storage import DB_PATH, init_db
from app.tools import FEMAFloodTool, USGSTool

def run_nightly_pipeline():
    """Run the nightly data ingestion and scoring pipeline."""
    logger.info("🌙 Starting nightly Land Intelligence pipeline")
    
    init_db()
    conn = sqlite3.connect(DB_PATH)
    
    # Phase 1: Ingest FEMA disaster data for target states
    target_states = ["TX", "AZ", "FL", "CO", "NC", "TN", "NM", "NV", "UT", "ID"]
    fema = FEMAFloodTool()
    
    disaster_counts = {}
    for state in target_states:
        try:
            result = fema.get_disaster_history(state)
            if result.success and result.data:
                disasters = result.data.get("DisasterDeclarationsSummaries", [])
                disaster_counts[state] = len(disasters)
                logger.info(f"  📥 FEMA: {state} — {len(disasters)} disasters loaded")
            else:
                logger.warning(f"  ⚠️ FEMA: {state} — no data")
        except Exception as e:
            logger.error(f"  ❌ FEMA: {state} — {e}")
    
    # Phase 2: Sample USGS water data for major metros
    metros = [
        ("TX", "Austin", 30.2672, -97.7431),
        ("AZ", "Phoenix", 33.4484, -112.0740),
        ("FL", "Tampa", 27.9506, -82.4572),
        ("CO", "Denver", 39.7392, -104.9903),
        ("NC", "Raleigh", 35.7796, -78.6382),
    ]
    
    usgs = USGSTool()
    water_sites = {}
    for state, city, lat, lon in metros:
        try:
            result = usgs.get_water_data(lat, lon)
            if result.success:
                ts = result.data.get("value", {}).get("timeSeries", [])
                water_sites[f"{state}_{city}"] = len(ts)
                logger.info(f"  📥 USGS: {city}, {state} — {len(ts)} water sites")
            else:
                logger.warning(f"  ⚠️ USGS: {city}, {state} — {result.error}")
        except Exception as e:
            logger.error(f"  ❌ USGS: {city}, {state} — {e}")
    
    # Phase 3: Score any existing profiles
    rows = conn.execute("SELECT parcel_id, data_json FROM land_profiles WHERE profit_score IS NULL").fetchall()
    scored_count = 0
    for parcel_id, data_json in rows:
        try:
            profile = LandProfile.model_validate_json(data_json)
            scored = score_profile(profile)
            conn.execute("""
                UPDATE land_profiles 
                SET profit_score = ?, risk_score = ?, last_updated = ?
                WHERE parcel_id = ?
            """, (
                scored.profit_score.overall_score if scored.profit_score else None,
                scored.risk_score.overall_risk if scored.risk_score else None,
                datetime.utcnow().isoformat(),
                parcel_id,
            ))
            scored_count += 1
        except Exception as e:
            logger.error(f"  ❌ Score failed for {parcel_id}: {e}")
    
    conn.commit()
    conn.close()
    
    # Summary
    summary = {
        "timestamp": datetime.utcnow().isoformat(),
        "disaster_states_loaded": len(disaster_counts),
        "water_sites_found": sum(water_sites.values()),
        "profiles_scored": scored_count,
        "target_states": target_states,
    }
    
    # Save summary
    summary_path = Path(__file__).parent.parent / "data" / "pipeline_runs"
    summary_path.mkdir(parents=True, exist_ok=True)
    run_file = summary_path / f"run_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    with open(run_file, "w") as f:
        json.dump(summary, f, indent=2)
    
    logger.info(f"✅ Pipeline complete: {summary}")
    return summary


if __name__ == "__main__":
    run_nightly_pipeline()
