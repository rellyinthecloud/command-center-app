#!/usr/bin/env python3
"""Test ingestion pipeline — fetch real parcels from ArcGIS and save to DB."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.arcgis_scraper import ArcGISScraper
from app.storage import count_profiles, get_top_parcels

print("🛡️ Land Intelligence — Real Data Ingestion Test")
print("=" * 50)

scraper = ArcGISScraper()

# Test 1: Fetch from Wake County, NC (known working ArcGIS)
print("\n📍 Test 1: Wake County, NC")
result = scraper.scrape_parcels("NC", "Wake", max_parcels=50)

if result.success:
    print(f"   ✅ Ingested: {result.data['ingested']} parcels")
    print(f"   📊 Total available: {result.data['total_available']}")
    print(f"   🔗 Source: {result.source}")
else:
    print(f"   ❌ Failed: {result.error}")

# Test 2: Check DB
print("\n📊 Database Status")
total = count_profiles()
print(f"   Total profiles: {total}")

if total > 0:
    print("\n🏆 Top Opportunities")
    top = get_top_parcels(limit=5)
    for row in top:
        print(f"   {row[0]} | Profit: {row[3]} | Risk: {row[4]}")
else:
    print("   No profiles yet. Need to find working county endpoint.")

print("\n" + "=" * 50)
