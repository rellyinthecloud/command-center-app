"""Land Intelligence Data Models — Strongly typed, Pydantic-validated."""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, validator


class GeoAddress(BaseModel):
    """Geographic address with coordinate precision."""

    street: Optional[str] = None
    city: str
    county: str
    state: str = Field(..., min_length=2, max_length=2)
    zip_code: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    parcel_number: Optional[str] = None


class OwnershipRecord(BaseModel):
    """Current and historical ownership data."""

    owner_name: Optional[str] = None
    owner_type: Optional[str] = None  # individual, llc, corp, trust, gov
    mailing_address: Optional[str] = None
    purchase_date: Optional[datetime] = None
    purchase_price: Optional[Decimal] = None
    tax_delinquent: bool = False
    tax_due: Optional[Decimal] = None
    foreclosure_status: Optional[str] = None


class ZoningClassification(BaseModel):
    """Zoning and land use classification."""

    current_zone: str
    allowed_uses: list[str] = []
    density_max: Optional[float] = None  # units per acre
    height_limit: Optional[float] = None  # feet
    setback_front: Optional[float] = None
    setback_side: Optional[float] = None
    setback_rear: Optional[float] = None
    flood_zone: Optional[str] = None
    pending_rezone: bool = False
    rezone_proposal: Optional[str] = None


class WaterData(BaseModel):
    """Water table and aquifer information."""

    aquifer_present: Optional[bool] = None
    water_table_depth_ft: Optional[float] = None
    well_production_gpm: Optional[float] = None
    water_rights: Optional[str] = None
    watershed: Optional[str] = None
    flood_risk_score: Optional[float] = Field(None, ge=0, le=100)


class MineralRights(BaseModel):
    """Oil, gas, mineral lease and survey data."""

    mineral_rights_owned: Optional[bool] = None
    oil_leases: list[dict] = []
    gas_leases: list[dict] = []
    geothermal_potential: Optional[float] = Field(None, ge=0, le=100)
    solar_potential: Optional[float] = Field(None, ge=0, le=100)
    wind_potential: Optional[float] = Field(None, ge=0, le=100)
    blm_lease_number: Optional[str] = None
    last_survey_date: Optional[datetime] = None


class DisasterHistory(BaseModel):
    """Natural disaster probability and history."""

    fema_flood_zone: Optional[str] = None
    wildfire_risk_score: Optional[float] = Field(None, ge=0, le=100)
    earthquake_risk_score: Optional[float] = Field(None, ge=0, le=100)
    tornado_risk_score: Optional[float] = Field(None, ge=0, le=100)
    hurricane_risk_score: Optional[float] = Field(None, ge=0, le=100)
    historical_events: list[dict] = []  # {type, date, severity}
    insurance_risk_tier: Optional[str] = None


class DemographicProjection(BaseModel):
    """Population and economic growth projections."""

    current_population: Optional[int] = None
    projected_population_2030: Optional[int] = None
    projected_population_2040: Optional[int] = None
    population_growth_rate: Optional[float] = None
    median_income: Optional[Decimal] = None
    job_growth_rate: Optional[float] = None
    major_employers: list[str] = []
    infrastructure_projects: list[str] = []


class ProfitScore(BaseModel):
    """Neural network + heuristic profit scoring."""

    overall_score: float = Field(..., ge=0, le=100)
    buy_score: float = Field(..., ge=0, le=100)
    hold_score: float = Field(..., ge=0, le=100)
    flip_score: float = Field(..., ge=0, le=100)
    develop_score: float = Field(..., ge=0, le=100)
    speculative_score: float = Field(..., ge=0, le=100)
    confidence: float = Field(..., ge=0, le=1)
    model_version: str
    computed_at: datetime

    @validator("overall_score", pre=True)
    def round_score(cls, v):  # noqa: N805
        return round(v, 2)


class RiskScore(BaseModel):
    """Composite risk assessment."""

    overall_risk: float = Field(..., ge=0, le=100)
    market_risk: float = Field(..., ge=0, le=100)
    environmental_risk: float = Field(..., ge=0, le=100)
    regulatory_risk: float = Field(..., ge=0, le=100)
    liquidity_risk: float = Field(..., ge=0, le=100)
    confidence: float = Field(..., ge=0, le=1)


class LandProfile(BaseModel):
    """Master land profile — the atomic unit of our intelligence."""

    parcel_id: str = Field(..., description="Unique composite: state_county_parcelnum")
    address: GeoAddress
    acreage: Optional[float] = None
    assessed_value: Optional[Decimal] = None
    market_value: Optional[Decimal] = None
    ownership: OwnershipRecord
    zoning: ZoningClassification
    water: WaterData
    minerals: MineralRights
    disasters: DisasterHistory
    demographics: DemographicProjection
    profit_score: Optional[ProfitScore] = None
    risk_score: Optional[RiskScore] = None
    data_completeness: float = Field(0.0, ge=0, le=1)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    data_sources: list[str] = []
    tags: list[str] = []

    class Config:
        json_encoders = {Decimal: str}
