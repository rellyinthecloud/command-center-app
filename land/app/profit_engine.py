"""Profit Scoring Engine — Heuristic v1, memory-efficient, CPU-optimized."""

import logging
from datetime import datetime
from typing import Optional

from .models import (
    DemographicProjection,
    DisasterHistory,
    LandProfile,
    MineralRights,
    ProfitScore,
    RiskScore,
    WaterData,
    ZoningClassification,
)

logger = logging.getLogger("land_intel.profit")

# Weights for profit scoring — tuned for $2K budget, raw land focus
WEIGHTS = {
    "price_ratio": 0.25,        # assessed vs market — lower = better buy
    "demographic_growth": 0.20,  # population + income trajectory
    "water_value": 0.15,         # water rights + aquifer presence
    "mineral_potential": 0.10,   # oil/gas/solar/wind potential
    "zoning_upside": 0.15,       # rezone probability + density potential
    "infrastructure": 0.10,     # nearby roads, power, projects
    "market_liquidity": 0.05,   # days on market proxy
}

# Risk weights
RISK_WEIGHTS = {
    "flood": 0.25,
    "fire": 0.20,
    "drought": 0.15,
    "market": 0.20,
    "regulatory": 0.20,
}


def _score_price_ratio(profile: LandProfile) -> float:
    """Score based on assessed vs potential market value.
    
    Lower assessed-to-market ratio = better buy opportunity.
    For raw land, assessed value often lags market significantly.
    """
    assessed = profile.assessed_value
    if not assessed or assessed <= 0:
        return 50.0  # neutral if no data
    
    # If we have market data, compare. Otherwise use heuristics.
    # Acreage-based heuristic: $500/acre = low value, $5000+/acre = high value
    acreage = profile.acreage or 1.0
    price_per_acre = float(assessed) / acreage
    
    if price_per_acre < 500:
        return 85.0  # very undervalued
    elif price_per_acre < 1500:
        return 70.0
    elif price_per_acre < 3000:
        return 55.0
    elif price_per_acre < 5000:
        return 40.0
    else:
        return 25.0  # expensive


def _score_demographics(demo: Optional[DemographicProjection]) -> float:
    """Score population and economic growth trajectory."""
    if not demo:
        return 50.0
    
    score = 50.0
    
    # Population growth
    if demo.population_growth_rate:
        if demo.population_growth_rate > 0.03:  # 3%+ annual
            score += 20
        elif demo.population_growth_rate > 0.015:
            score += 10
        elif demo.population_growth_rate < 0:
            score -= 15
    
    # Income growth
    if demo.median_income:
        income_val = float(demo.median_income)
        if income_val > 75000:
            score += 10
        elif income_val < 35000:
            score -= 10
    
    # Job growth
    if demo.job_growth_rate:
        if demo.job_growth_rate > 0.05:
            score += 10
        elif demo.job_growth_rate < 0:
            score -= 10
    
    # Infrastructure projects
    if demo.infrastructure_projects:
        score += min(len(demo.infrastructure_projects) * 3, 15)
    
    return max(0, min(100, score))


def _score_water(water: Optional[WaterData]) -> float:
    """Score water resource value. Critical in arid states."""
    if not water:
        return 40.0  # unknown = moderate discount
    
    score = 50.0
    
    if water.aquifer_present:
        score += 25
    
    if water.water_table_depth_ft:
        if water.water_table_depth_ft < 50:
            score += 20  # shallow = easy access
        elif water.water_table_depth_ft < 150:
            score += 10
        else:
            score -= 10  # deep = expensive well
    
    if water.well_production_gpm:
        if water.well_production_gpm > 10:
            score += 15
        elif water.well_production_gpm > 5:
            score += 5
    
    if water.water_rights:
        score += 10  # having rights is valuable
    
    return max(0, min(100, score))


def _score_minerals(minerals: Optional[MineralRights]) -> float:
    """Score mineral/energy potential."""
    if not minerals:
        return 30.0
    
    score = 30.0
    
    if minerals.mineral_rights_owned:
        score += 20
    
    if minerals.oil_leases:
        score += min(len(minerals.oil_leases) * 5, 20)
    
    if minerals.gas_leases:
        score += min(len(minerals.gas_leases) * 5, 20)
    
    # Renewable potential
    if minerals.solar_potential and minerals.solar_potential > 70:
        score += 15
    if minerals.wind_potential and minerals.wind_potential > 70:
        score += 10
    if minerals.geothermal_potential and minerals.geothermal_potential > 50:
        score += 15
    
    return max(0, min(100, score))


def _score_zoning(zoning: Optional[ZoningClassification]) -> float:
    """Score zoning upside potential."""
    if not zoning:
        return 40.0
    
    score = 40.0
    
    # Current zoning value
    zone_values = {
        "agricultural": 30,
        "residential": 60,
        "commercial": 70,
        "industrial": 65,
        "mixed_use": 75,
        "vacant": 35,
        "rural": 35,
    }
    zone_lower = zoning.current_zone.lower()
    for zone, val in zone_values.items():
        if zone in zone_lower:
            score = val
            break
    
    # Density potential
    if zoning.density_max and zoning.density_max > 5:
        score += 15
    
    # Height limits
    if zoning.height_limit and zoning.height_limit > 50:
        score += 10
    
    # Pending rezone = big upside
    if zoning.pending_rezone:
        score += 20
    
    # Flood zone = discount
    if zoning.flood_zone and "a" in zoning.flood_zone.lower():
        score -= 15
    
    return max(0, min(100, score))


def _score_infrastructure(profile: LandProfile) -> float:
    """Score infrastructure and access."""
    score = 50.0
    
    # County population as proxy for infrastructure
    demo = profile.demographics
    if demo and demo.current_population:
        if demo.current_population > 500000:
            score += 20
        elif demo.current_population > 100000:
            score += 10
        elif demo.current_population < 10000:
            score -= 10
    
    # Major employers = jobs = demand
    if demo and demo.major_employers:
        score += min(len(demo.major_employers) * 3, 15)
    
    # Zoning allowed uses
    if profile.zoning.allowed_uses:
        # More allowed uses = more flexible = better
        score += min(len(profile.zoning.allowed_uses), 10)
    
    return max(0, min(100, score))


def _score_market_liquidity(profile: LandProfile) -> float:
    """Score how easy it is to sell."""
    score = 50.0
    
    # Population density proxy
    demo = profile.demographics
    if demo and demo.current_population:
        if demo.current_population > 250000:
            score += 25
        elif demo.current_population > 50000:
            score += 10
    
    # County with assessor online = more liquid
    if profile.data_sources:
        online_sources = [s for s in profile.data_sources if "assessor" in s.lower()]
        if online_sources:
            score += 10
    
    return max(0, min(100, score))


def calculate_profit_score(profile: LandProfile) -> ProfitScore:
    """Calculate comprehensive profit score for a land parcel.
    
    Returns ProfitScore with overall + component scores.
    """
    # Component scores
    buy_score = _score_price_ratio(profile)
    demographic_score = _score_demographics(profile.demographics)
    water_score = _score_water(profile.water)
    mineral_score = _score_minerals(profile.minerals)
    zoning_score = _score_zoning(profile.zoning)
    infra_score = _score_infrastructure(profile)
    liquidity_score = _score_market_liquidity(profile)
    
    # Calculate overall using weights
    overall = (
        buy_score * WEIGHTS["price_ratio"] +
        demographic_score * WEIGHTS["demographic_growth"] +
        water_score * WEIGHTS["water_value"] +
        mineral_score * WEIGHTS["mineral_potential"] +
        zoning_score * WEIGHTS["zoning_upside"] +
        infra_score * WEIGHTS["infrastructure"] +
        liquidity_score * WEIGHTS["market_liquidity"]
    )
    
    # Hold score: demographics + mineral appreciation
    hold_score = (
        demographic_score * 0.4 +
        mineral_score * 0.3 +
        water_score * 0.2 +
        zoning_score * 0.1
    )
    
    # Flip score: price ratio + liquidity
    flip_score = (
        buy_score * 0.5 +
        liquidity_score * 0.3 +
        infra_score * 0.2
    )
    
    # Develop score: zoning + infrastructure + demographics
    develop_score = (
        zoning_score * 0.4 +
        infra_score * 0.3 +
        demographic_score * 0.2 +
        water_score * 0.1
    )
    
    # Speculative: minerals + water + zoning changes
    speculative_score = (
        mineral_score * 0.4 +
        water_score * 0.3 +
        zoning_score * 0.3
    )
    
    # Data completeness affects confidence
    completeness = profile.data_completeness
    confidence = max(0.3, min(1.0, completeness))
    
    return ProfitScore(
        overall_score=round(overall, 2),
        buy_score=round(buy_score, 2),
        hold_score=round(hold_score, 2),
        flip_score=round(flip_score, 2),
        develop_score=round(develop_score, 2),
        speculative_score=round(speculative_score, 2),
        confidence=round(confidence, 2),
        model_version="profit_heuristic_v1.0",
        computed_at=datetime.utcnow(),
    )


def calculate_risk_score(profile: LandProfile) -> RiskScore:
    """Calculate composite risk score.
    
    Lower = better (less risk). 0-100 scale.
    """
    disasters = profile.disasters
    
    # Environmental risk
    env_risk = 30.0
    if disasters:
        # Use FEMA flood zone as proxy for flood risk
        if disasters.fema_flood_zone:
            zone = disasters.fema_flood_zone.lower()
            if "a" in zone or "v" in zone:  # High-risk zones
                env_risk += 25
            elif "x" in zone:  # Moderate
                env_risk += 10
        if disasters.wildfire_risk_score:
            env_risk += disasters.wildfire_risk_score * 0.3
        if disasters.earthquake_risk_score:
            env_risk += disasters.earthquake_risk_score * 0.2
        if disasters.hurricane_risk_score:
            env_risk += disasters.hurricane_risk_score * 0.2
        if disasters.tornado_risk_score:
            env_risk += disasters.tornado_risk_score * 0.1
    
    # Market risk
    market_risk = 30.0
    demo = profile.demographics
    if demo:
        if demo.population_growth_rate and demo.population_growth_rate < 0:
            market_risk += 20
        if not demo.major_employers:
            market_risk += 10
    
    # Regulatory risk
    reg_risk = 25.0
    if profile.zoning.pending_rezone:
        reg_risk += 10  # uncertainty
    if profile.water.water_rights is None:
        reg_risk += 15  # water rights unknown = risk
    
    # Liquidity risk
    liq_risk = 25.0
    if demo and demo.current_population:
        if demo.current_population < 10000:
            liq_risk += 20
        elif demo.current_population < 50000:
            liq_risk += 10
    
    overall = (
        env_risk * RISK_WEIGHTS["flood"] +
        env_risk * RISK_WEIGHTS["fire"] +  # proxy
        market_risk * RISK_WEIGHTS["market"] +
        reg_risk * RISK_WEIGHTS["regulatory"] +
        liq_risk * RISK_WEIGHTS["drought"]  # proxy for access
    )
    
    return RiskScore(
        overall_risk=round(min(100, overall), 2),
        market_risk=round(market_risk, 2),
        environmental_risk=round(min(100, env_risk), 2),
        regulatory_risk=round(reg_risk, 2),
        liquidity_risk=round(liq_risk, 2),
        confidence=round(profile.data_completeness, 2),
    )


def score_profile(profile: LandProfile) -> LandProfile:
    """Score a profile in-place. Updates profit_score and risk_score fields.
    
    Returns the updated profile for chaining.
    """
    try:
        profile.profit_score = calculate_profit_score(profile)
        profile.risk_score = calculate_risk_score(profile)
        logger.info(f"Scored {profile.parcel_id}: profit={profile.profit_score.overall_score}, risk={profile.risk_score.overall_risk}")
    except Exception as e:
        logger.error(f"Failed to score {profile.parcel_id}: {e}")
        # Set default scores on failure
        profile.profit_score = ProfitScore(
            overall_score=0, buy_score=0, hold_score=0, flip_score=0,
            develop_score=0, speculative_score=0, confidence=0,
            model_version="error", computed_at=datetime.utcnow(),
        )
        profile.risk_score = RiskScore(
            overall_risk=100, market_risk=100, environmental_risk=100,
            regulatory_risk=100, liquidity_risk=100, confidence=0,
        )
    
    return profile
