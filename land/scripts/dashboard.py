#!/usr/bin/env python3
"""Land Intelligence Dashboard — Quick status summary."""

import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "land_intel.db"
RUNS_PATH = Path(__file__).parent.parent / "data" / "pipeline_runs"


def show_dashboard():
    """Print a quick status dashboard."""
    print("=" * 60)
    print("🛡️  LAND INTELLIGENCE ENTITY — STATUS DASHBOARD")
    print("=" * 60)
    
    # DB stats
    try:
        conn = sqlite3.connect(DB_PATH)
        total = conn.execute("SELECT COUNT(*) FROM land_profiles").fetchone()[0]
        scored = conn.execute("SELECT COUNT(*) FROM land_profiles WHERE profit_score IS NOT NULL").fetchone()[0]
        high_profit = conn.execute("SELECT COUNT(*) FROM land_profiles WHERE profit_score >= 65").fetchone()[0]
        top = conn.execute("SELECT parcel_id, state, county, profit_score FROM land_profiles ORDER BY profit_score DESC LIMIT 5").fetchall()
        conn.close()
        
        print(f"\n📊 DATABASE")
        print(f"   Total profiles:     {total}")
        print(f"   Scored:             {scored}")
        print(f"   High profit (≥65):  {high_profit}")
        
        if top:
            print(f"\n🏆 TOP OPPORTUNITIES")
            for parcel_id, state, county, profit in top:
                print(f"   {parcel_id} ({county}, {state}): {profit}/100")
    except Exception as e:
        print(f"\n⚠️  DB error: {e}")
    
    # Pipeline runs
    try:
        runs = sorted(RUNS_PATH.glob("run_*.json"), reverse=True)
        if runs:
            latest = json.load(open(runs[0]))
            print(f"\n🌙 LAST PIPELINE RUN")
            print(f"   Timestamp:      {latest.get('timestamp', 'N/A')}")
            print(f"   States loaded:  {latest.get('disaster_states_loaded', 0)}")
            print(f"   Water sites:    {latest.get('water_sites_found', 0)}")
            print(f"   Profiles scored: {latest.get('profiles_scored', 0)}")
    except Exception:
        pass
    
    # Sources
    try:
        idx = Path(__file__).parent.parent / "data" / "research" / "nationwide_sources_index.json"
        if idx.exists():
            data = json.load(open(idx))
            sources = data.get("sources", [])
            print(f"\n📡 DATA SOURCES")
            print(f"   Total cataloged:  {len(sources)}")
            from collections import Counter
            counts = Counter([s["source_type"] for s in sources])
            for t, c in sorted(counts.items()):
                print(f"   {t:12s}: {c}")
    except Exception:
        pass
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    show_dashboard()
