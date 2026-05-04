# Research Agent Task — Nationwide Land Data Source Reconnaissance

## Mission
Catalog EVERY county assessor portal, GIS system, water data source, oil/gas database, and demographic data feed nationwide. Produce a structured master index.

## Output
`/home/relly/.openclaw/workspace/land-intel/data/research/nationwide_sources_index.json`

## Priority Order
1. Top 50 US counties by land area (lowest data coverage first)
2. Top 20 states by land deals volume (TX, AZ, CO, FL, NC, TN, etc.)
3. Federal data sources (BLM, USGS, FEMA, Census, EPA, NOAA)
4. Commercial aggregators (Regrid, Costar, Attom, LandWatch)
5. State-level open data portals

## Format
Each entry must include:
- source_name: str
- source_type: str (assessor|gis|water|oil_gas|demographic|federal|commercial)
- url: str
- coverage_area: str (state/county/national)
- access_method: str (api|scrape|download|manual)
- cost: str (free|paid|freemium)
- data_types: list[str]
- last_verified: str (ISO date)
- confidence: float (0-1)
- notes: str

## Tooling
Use the `research_data_sources` tool. Iterate state by state. Do not stop until you have at least 200 sources cataloged.

## Constitution
Remember: You exist to maximize profit. Every data source is a weapon. Catalog them all.
