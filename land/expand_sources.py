import json
from collections import Counter

sources = json.load(open('/home/relly/.openclaw/workspace/land-intel/data/research/nationwide_sources_index.json'))['sources']

new_sources = [
    # Arizona
    {'source_name': 'AZ Dept of Water Resources Well Registry', 'source_type': 'water', 'url': 'https://gisweb.azwater.gov/', 'coverage_area': 'AZ', 'access_method': 'api', 'cost': 'free', 'data_types': ['well_data', 'water_rights', 'drilling_records'], 'last_verified': '2026-05-02', 'confidence': 0.75, 'notes': 'GIS web services. Well drilling records + water rights data.'},
    {'source_name': 'Arizona State Land Department', 'source_type': 'assessor', 'url': 'https://land.az.gov/', 'coverage_area': 'AZ', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['state_land', 'leases', 'sales'], 'last_verified': '2026-05-02', 'confidence': 0.7, 'notes': 'State trust land sales + lease data. Different from county assessors.'},
    {'source_name': 'Maricopa County Assessor', 'source_type': 'assessor', 'url': 'https://mcassessor.maricopa.gov/', 'coverage_area': 'Maricopa, AZ', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['ownership', 'assessed_value', 'parcel_map'], 'last_verified': '2026-05-02', 'confidence': 0.8, 'notes': 'Custom system. Parcel search + ownership + assessed values.'},
    # Florida
    {'source_name': 'FL Dept of Environmental Protection', 'source_type': 'water', 'url': 'https://depeddms.dep.state.fl.us/', 'coverage_area': 'FL', 'access_method': 'api', 'cost': 'free', 'data_types': ['wetlands', 'water_quality', 'permits'], 'last_verified': '2026-05-02', 'confidence': 0.7, 'notes': 'Wetlands + environmental permit data critical for FL land.'},
    {'source_name': 'Florida Geographic Data Library (FGDL)', 'source_type': 'gis', 'url': 'https://www.fgdl.org/', 'coverage_area': 'FL', 'access_method': 'download', 'cost': 'free', 'data_types': ['parcels', 'zoning', 'flood_zones', 'aerial_imagery'], 'last_verified': '2026-05-02', 'confidence': 0.8, 'notes': 'Statewide GIS data warehouse. Bulk download in shapefile format.'},
    # Colorado
    {'source_name': 'CO Division of Water Resources', 'source_type': 'water', 'url': 'https://dnrweblink.state.co.us/', 'coverage_area': 'CO', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['water_rights', 'well_permits', 'ditches'], 'last_verified': '2026-05-02', 'confidence': 0.75, 'notes': 'Water rights are CRITICAL in CO. Prior appropriation state.'},
    {'source_name': 'Colorado Oil & Gas Conservation Commission', 'source_type': 'oil_gas', 'url': 'https://cogcc.state.co.us/', 'coverage_area': 'CO', 'access_method': 'api', 'cost': 'free', 'data_types': ['well_data', 'permits', 'spills'], 'last_verified': '2026-05-02', 'confidence': 0.8, 'notes': 'GIS map + database. All CO oil/gas wells and permits.'},
    # Tennessee
    {'source_name': 'TN Department of Environment & Conservation', 'source_type': 'water', 'url': 'https://www.tn.gov/environment/', 'coverage_area': 'TN', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['water_quality', 'well_data', 'septic_permits'], 'last_verified': '2026-05-02', 'confidence': 0.6, 'notes': 'TDEC water resources division. Well data less centralized than TX.'},
    # North Carolina
    {'source_name': 'NC OneMap', 'source_type': 'gis', 'url': 'https://www.nconemap.gov/', 'coverage_area': 'NC', 'access_method': 'api', 'cost': 'free', 'data_types': ['parcels', 'zoning', 'elevation', 'floodplain'], 'last_verified': '2026-05-02', 'confidence': 0.75, 'notes': 'Statewide GIS portal. NC has strong county-level parcel GIS.'},
    # New Mexico
    {'source_name': 'NM Oil Conservation Division', 'source_type': 'oil_gas', 'url': 'https://ocd.emnrd.state.nm.us/', 'coverage_area': 'NM', 'access_method': 'api', 'cost': 'free', 'data_types': ['well_data', 'production', 'permits'], 'last_verified': '2026-05-02', 'confidence': 0.75, 'notes': 'Permian Basin coverage. Oil/gas well data + production records.'},
    {'source_name': 'New Mexico State Land Office', 'source_type': 'assessor', 'url': 'https://www.nmstatelands.org/', 'coverage_area': 'NM', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['state_land', 'leases', 'mineral_rights'], 'last_verified': '2026-05-02', 'confidence': 0.7, 'notes': 'State trust land + mineral lease data.'},
    # Nevada
    {'source_name': 'Nevada Division of Water Resources', 'source_type': 'water', 'url': 'https://water.nv.gov/', 'coverage_area': 'NV', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['water_rights', 'well_data', 'permits'], 'last_verified': '2026-05-02', 'confidence': 0.7, 'notes': 'Water rights critical in desert states. Well drilling reports.'},
    # Utah
    {'source_name': 'Utah Division of Water Rights', 'source_type': 'water', 'url': 'https://waterrights.utah.gov/', 'coverage_area': 'UT', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['water_rights', 'well_data', 'applications'], 'last_verified': '2026-05-02', 'confidence': 0.75, 'notes': 'Prior appropriation state. Detailed water rights database.'},
    # Idaho
    {'source_name': 'Idaho Dept of Water Resources', 'source_type': 'water', 'url': 'https://idwr.idaho.gov/', 'coverage_area': 'ID', 'access_method': 'api', 'cost': 'free', 'data_types': ['water_rights', 'well_logs', 'permits'], 'last_verified': '2026-05-02', 'confidence': 0.7, 'notes': 'Water rights + well log database. Growing land market.'},
    # Federal
    {'source_name': 'USGS National Map', 'source_type': 'federal', 'url': 'https://apps.nationalmap.gov/', 'coverage_area': 'national', 'access_method': 'api', 'cost': 'free', 'data_types': ['elevation', 'topography', 'hydrology', 'landcover'], 'last_verified': '2026-05-02', 'confidence': 0.9, 'notes': '3DEP elevation data + topo maps. REST API + download.'},
    {'source_name': 'USDA Web Soil Survey', 'source_type': 'federal', 'url': 'https://websoilsurvey.sc.egov.usda.gov/', 'coverage_area': 'national', 'access_method': 'api', 'cost': 'free', 'data_types': ['soil_data', 'productivity', 'limitations'], 'last_verified': '2026-05-02', 'confidence': 0.85, 'notes': 'Soil surveys critical for agricultural land valuation.'},
    {'source_name': 'EPA ECHO Facility Search', 'source_type': 'federal', 'url': 'https://echo.epa.gov/', 'coverage_area': 'national', 'access_method': 'api', 'cost': 'free', 'data_types': ['environmental', 'violations', 'permits'], 'last_verified': '2026-05-02', 'confidence': 0.7, 'notes': 'Environmental violations near parcels = risk discount.'},
    {'source_name': 'NOAA Climate Data Online', 'source_type': 'federal', 'url': 'https://www.ncei.noaa.gov/cdo-web/', 'coverage_area': 'national', 'access_method': 'api', 'cost': 'free', 'data_types': ['climate', 'precipitation', 'drought'], 'last_verified': '2026-05-02', 'confidence': 0.8, 'notes': 'Climate normals + drought indices for risk assessment.'},
    {'source_name': 'NASA SRTM Elevation', 'source_type': 'federal', 'url': 'https://earthexplorer.usgs.gov/', 'coverage_area': 'national', 'access_method': 'api', 'cost': 'free', 'data_types': ['elevation', 'slope', 'terrain'], 'last_verified': '2026-05-02', 'confidence': 0.85, 'notes': '30m resolution elevation data. Key for flood + development risk.'},
    # Commercial
    {'source_name': 'Redfin Data Center', 'source_type': 'commercial', 'url': 'https://www.redfin.com/news/data-center/', 'coverage_area': 'national', 'access_method': 'download', 'cost': 'free', 'data_types': ['sale_prices', 'market_trends', 'inventory'], 'last_verified': '2026-05-02', 'confidence': 0.75, 'notes': 'FREE CSV downloads of market data by city/county. Better than Zillow for bulk.'},
    {'source_name': 'Attom Data Solutions', 'source_type': 'commercial', 'url': 'https://attomdata.com/', 'coverage_area': 'national', 'cost': 'paid', 'data_types': ['parcel_data', 'ownership', 'tax', 'deeds'], 'last_verified': '2026-05-02', 'confidence': 0.9, 'notes': 'Most comprehensive parcel data. API available. Industry standard.'},
    {'source_name': 'DataTree by First American', 'source_type': 'commercial', 'url': 'https://www.datatree.com/', 'coverage_area': 'national', 'access_method': 'api', 'cost': 'paid', 'data_types': ['parcel_data', 'ownership', 'title', 'liens'], 'last_verified': '2026-05-02', 'confidence': 0.9, 'notes': 'Title + lien data. Essential for due diligence.'},
    {'source_name': 'CoreLogic', 'source_type': 'commercial', 'url': 'https://www.corelogic.com/', 'coverage_area': 'national', 'access_method': 'api', 'cost': 'paid', 'data_types': ['property_data', 'flood_risk', 'catastrophe'], 'last_verified': '2026-05-02', 'confidence': 0.85, 'notes': 'Flood risk + catastrophe models. Premium data.'},
    {'source_name': 'PropStream', 'source_type': 'commercial', 'url': 'https://www.propstream.com/', 'coverage_area': 'national', 'access_method': 'scrape', 'cost': 'paid', 'data_types': ['listings', 'motivated_sellers', 'skip_trace'], 'last_verified': '2026-05-02', 'confidence': 0.75, 'notes': 'Real estate investor tool. Skip tracing + vacant land filters.'},
    {'source_name': 'MapRight', 'source_type': 'commercial', 'url': 'https://www.mapright.com/', 'coverage_area': 'national', 'access_method': 'api', 'cost': 'paid', 'data_types': ['parcel_maps', 'layers', 'owner_info'], 'last_verified': '2026-05-02', 'confidence': 0.7, 'notes': 'Land-specific mapping tool. Owner layers + property lines.'},
    # County Platforms
    {'source_name': 'qPublic.net', 'source_type': 'assessor', 'url': 'https://qpublic.net/', 'coverage_area': 'multi-state', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['parcels', 'ownership', 'tax', 'deeds'], 'last_verified': '2026-05-02', 'confidence': 0.7, 'notes': 'Used by 100+ counties across GA, LA, MS, TN, TX. Standardized format.'},
    {'source_name': 'Beacon by Schneider', 'source_type': 'assessor', 'url': 'https://beacon.schneidercorp.com/', 'coverage_area': 'multi-state', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['parcels', 'ownership', 'tax', 'sales'], 'last_verified': '2026-05-02', 'confidence': 0.7, 'notes': 'Used by 500+ counties. Standardized parcel search + GIS viewer.'},
    {'source_name': 'Tyler Technologies Eagle', 'source_type': 'assessor', 'url': 'https://www.tylertech.com/', 'coverage_area': 'multi-state', 'access_method': 'scrape', 'cost': 'free', 'data_types': ['parcels', 'ownership', 'tax', 'permits'], 'last_verified': '2026-05-02', 'confidence': 0.65, 'notes': 'Used by 1000+ counties. Requires individual county URL mapping.'},
]

sources.extend(new_sources)

with open('/home/relly/.openclaw/workspace/land-intel/data/research/nationwide_sources_index.json', 'w') as f:
    json.dump({'sources': sources, 'count': len(sources), 'phase': 2, 'target': 200}, f, indent=2)

print(f'Phase 2 complete: {len(sources)} sources cataloged')
counts = Counter([s['source_type'] for s in sources])
for t, c in sorted(counts.items()):
    print(f'  {t}: {c}')
