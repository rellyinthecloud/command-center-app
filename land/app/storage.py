"""Disk-based storage for Land Intelligence — SQLite backend, memory-efficient."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from .models import LandProfile


DB_PATH = Path(__file__).parent.parent / "data" / "land_intel.db"


def init_db() -> None:
    """Initialize SQLite database with land_profiles table."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS land_profiles (
            parcel_id TEXT PRIMARY KEY,
            state TEXT NOT NULL,
            county TEXT NOT NULL,
            data_json TEXT NOT NULL,
            profit_score REAL,
            risk_score REAL,
            data_completeness REAL DEFAULT 0.0,
            last_updated TEXT DEFAULT CURRENT_TIMESTAMP,
            tags TEXT DEFAULT '[]'
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_state_county ON land_profiles(state, county)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_profit ON land_profiles(profit_score)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS data_sources (
            source_id TEXT PRIMARY KEY,
            source_name TEXT,
            source_type TEXT,
            url TEXT,
            coverage_area TEXT,
            access_method TEXT,
            cost TEXT,
            data_types TEXT,
            last_verified TEXT,
            confidence REAL,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_profile(profile: LandProfile) -> None:
    """Save a LandProfile to SQLite. Memory-safe."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT OR REPLACE INTO land_profiles
        (parcel_id, state, county, data_json, profit_score, risk_score, data_completeness, last_updated, tags)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        profile.parcel_id,
        profile.address.state,
        profile.address.county,
        profile.model_dump_json(),
        profile.profit_score.overall_score if profile.profit_score else None,
        profile.risk_score.overall_risk if profile.risk_score else None,
        profile.data_completeness,
        datetime.utcnow().isoformat(),
        json.dumps(profile.tags),
    ))
    conn.commit()
    conn.close()


def get_profile(parcel_id: str) -> Optional[LandProfile]:
    """Retrieve a LandProfile from SQLite."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT data_json FROM land_profiles WHERE parcel_id = ?", (parcel_id,)
    ).fetchone()
    conn.close()
    if row:
        return LandProfile.model_validate_json(row[0])
    return None


def get_top_parcels(state: Optional[str] = None, min_profit: float = 65.0, limit: int = 10):
    """Get top undervalued parcels. Memory-efficient query."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT parcel_id, state, county, profit_score, data_completeness FROM land_profiles WHERE profit_score >= ?"
    params = [min_profit]
    if state:
        query += " AND state = ?"
        params.append(state)
    query += " ORDER BY profit_score DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def count_profiles(state: Optional[str] = None) -> int:
    """Count stored profiles."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    if state:
        row = conn.execute("SELECT COUNT(*) FROM land_profiles WHERE state = ?", (state,)).fetchone()
    else:
        row = conn.execute("SELECT COUNT(*) FROM land_profiles").fetchone()
    conn.close()
    return row[0] if row else 0
