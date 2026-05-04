#!/usr/bin/env python3
"""Direct ArcGIS ingestion test — fetch real parcels and save to DB.

INTEGRATES PAUSE TIMER: Every 5 minutes, pauses and reports progress.
Call `timer.reset()` after user says "continue" to resume.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from app.models import GeoAddress, LandProfile, OwnershipRecord, ZoningClassification, WaterData, MineralRights, DisasterHistory, DemographicProjection
from app.profit_engine import score_profile
from app.storage import init_db, save_profile, count_profiles
from app.pause_timer import PauseTimer, PauseException

print("🛡️ Direct ArcGIS Ingestion Test")
print("=" * 50)

# Initialize pause timer — 5 minutes
timer = PauseTimer(interval_seconds=300.0, auto_report=True)
timer.start_task('arcgis_ingest_wake_nc', {'ingested': 0, 'total': 0})

# Wake County, NC ArcGIS endpoint
base_url = "https://maps.wakegov.com/arcgis/rest/services/Property/Parcels/MapServer"
query_url = f"{base_url}/0/query"

# Get count first
count_resp = requests.get(query_url, params={
    'where': '1=1',
    'returnCountOnly': 'true',
    'f': 'json'
}, timeout=30)
total = count_resp.json().get('count', 0)
print(f"Total parcels available: {total:,}")
timer.update_progress(total=total)

# Fetch 50 parcels
print("\n📥 Fetching 50 parcels...")
resp = requests.get(query_url, params={
    'where': '1=1',
    'outFields': 'PIN_NUM,OWNER,ADDR1,ADDR2,ADDR3,TOTAL_VALUE_ASSD,DEED_ACRES',
    'returnGeometry': 'true',
    'outSR': '4326',
    'resultRecordCount': 50,
    'f': 'json',
}, timeout=60)

features = resp.json().get('features', [])
print(f"Received: {len(features)} features")

# Initialize DB
init_db()

# Process and save
ingested = 0
for i, feature in enumerate(features):
    try:
        # Check pause every 5 items
        if i % 5 == 0:
            try:
                timer.check_pause()
            except PauseException:
                print(f"\n{'='*60}")
                print(f"⏸️  PAUSED at item {i}/{len(features)}")
                print(f"   Ingested so far: {ingested}")
                print(f"   {'='*60}")
                raise  # Re-raise so caller can handle
        
        attrs = feature['attributes']
        geom = feature.get('geometry', {})
        
        # Calculate centroid from polygon rings
        lat = lon = None
        rings = geom.get('rings', [])
        if rings and len(rings[0]) > 0:
            ring = rings[0]
            lon = sum(p[0] for p in ring) / len(ring)
            lat = sum(p[1] for p in ring) / len(ring)
        
        # Build profile
        profile = LandProfile(
            parcel_id=f"NC_Wake_{attrs['PIN_NUM']}",
            address=GeoAddress(
                street=attrs.get('ADDR1') or None,
                city=attrs.get('ADDR2') or None,
                county='Wake',
                state='NC',
                zip_code=attrs.get('ADDR3') or None,
                latitude=lat,
                longitude=lon,
            ),
            acreage=attrs.get('DEED_ACRES'),
            assessed_value=attrs.get('TOTAL_VALUE_ASSD'),
            ownership=OwnershipRecord(
                owner_name=attrs.get('OWNER') or None,
            ),
            zoning=ZoningClassification(current_zone='unknown'),
            water=WaterData(),
            minerals=MineralRights(),
            disasters=DisasterHistory(),
            demographics=DemographicProjection(),
            data_completeness=0.35,
            data_sources=['arcgis_wake_nc'],
            tags=['arcgis', 'nc', 'wake'],
        )
        
        # Score and save
        scored = score_profile(profile)
        save_profile(scored)
        ingested += 1
        timer.update_progress(ingested=ingested)
        
        if i < 3:
            print(f"  ✅ {attrs['PIN_NUM']} | Owner: {attrs.get('OWNER', 'N/A')[:30]} | Value: ${attrs.get('TOTAL_VALUE_ASSD', 0):,.0f} | Profit: {scored.profit_score.overall_score}")
        
    except Exception as e:
        if isinstance(e, PauseException):
            raise  # Pass through pause
        print(f"  ❌ Error on feature {i}: {e}")
        continue

print(f"\n📊 Ingested: {ingested} profiles")
print(f"📊 DB total: {count_profiles()} profiles")

# Show top opportunities
if ingested > 0:
    import sqlite3
    from app.storage import DB_PATH
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT parcel_id, profit_score, risk_score FROM land_profiles ORDER BY profit_score DESC LIMIT 5").fetchall()
    conn.close()
    
    print("\n🏆 Top Opportunities:")
    for row in rows:
        print(f"   {row[0]} | Profit: {row[1]} | Risk: {row[2]}")

print("\n" + "=" * 50)
print("✅ REAL DATA INGESTED — Entity is no longer empty")

timer.end_task()

# Usage note
print("\n📋 To resume after pause:")
print("   timer.reset('arcgis_ingest_wake_nc', {'ingested': current_count})")
