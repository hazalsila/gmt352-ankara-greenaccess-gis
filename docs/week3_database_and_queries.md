# Week 3 Deliverable — Real-Life Dataset Integration, Spatial Database Realisation & Analytical Queries

**Course:** GMT 352 – Geographical Information Systems (Hacettepe University, Department of Geomatics Engineering)  
**Instructor:** Dr. Berk Anbaroğlu  
**Project Title:** **Ankara GreenAccess GIS**  
**Milestone:** Week 3 (22 December) — Real-Life Dataset Integration, Database Realisation ($\ge 200$ rows per table), Spatial SQL Queries ($\ge 5$ queries) & Initial Insights

---

## 1. Real-Life Geospatial Dataset Integration

To ground **Ankara GreenAccess GIS** in real-world metropolitan geography rather than purely synthetic coordinates, three real-life vector datasets covering central metropolitan **Ankara, Turkey** (`39.80°N–40.05°N, 32.56°E–33.02°E`, **EPSG:4326 WGS84**) were acquired directly from **OpenStreetMap (OSM)** via the Overpass API (`scripts/fetch_osm_ankara.py`, licensed under ODbL 1.0):

| Raw OSM Layer | File (`data/raw/`) | Raw Elements Fetched | Cleaned & Loaded into Database | Real-Life Attributes Preserved |
| :--- | :--- | :---: | :---: | :--- |
| **Ankara Neighborhoods (*Mahalleler*)** | `osm_ankara_neighborhoods.json` | 710 | **250 rows** (`neighborhood`) | Real `osm_id`, Turkish neighborhood names, district assignment across 9 central districts, WGS84 centroids |
| **Urban Green & Open Public Spaces** | `osm_ankara_green_spaces.json` | 954 | **450 rows** (`green_space`) | Real `osm_id`, park/garden/playground names (e.g., *Abdi İpekçi Parkı*, *Yunus Emre Parkı*, *Kayalar Parkı*), categories, bounding-box derived metric areas ($m^2$), native OSM tags (`wheelchair`, `lit`, `access`), WGS84 coordinates |
| **Public Transit Stops (EGO / Metro / Rail)** | `osm_ankara_transit_stops.json` | 4,643 | **500 rows** (`transit_stop`) | Real `osm_id`, real bus/metro/Başkentray stop names, operator names, wheelchair boarding tags, WGS84 coordinates |

All cleaned spatial tables are additionally exported to an OGC-standard **GeoPackage** (`data/processed/ankara_greenaccess.gpkg`) ready for immediate inspection and cartographic styling in **QGIS**.

---

## 2. Database Realisation Summary ($\ge 200$ Rows per Table)

The 7-entity relational spatial schema is implemented in two fully synchronized formats:
1. **PostgreSQL + PostGIS Production SQL:** [`database/01_schema_postgis.sql`](../database/01_schema_postgis.sql) (DDL with `GEOMETRY(Point, 4326)`, `GIST` spatial indexes, `CHECK` constraints, and foreign keys) and [`database/02_seed_data_postgis.sql`](../database/02_seed_data_postgis.sql) (2,336 lines of `INSERT` statements using `ST_SetSRID(ST_MakePoint(...), 4326)`).
2. **Executable Local Spatial SQLite Database:** [`database/ankara_greenaccess.db`](../database/ankara_greenaccess.db) (built reproducibly via `scripts/build_database.py` with `PRAGMA foreign_keys = ON` and verified with **0 referential integrity violations**).

### Verified Table Row Counts

| # | Entity Table | Row Count | Data Source | Rubric Check ($\ge 200$) |
| :-: | :--- | :---: | :--- | :---: |
| 1 | `neighborhood` | **250** | Real OSM Ankara *Mahalleler* + calibrated demographic indices | PASS ($\ge 200$) |
| 2 | `green_space` | **450** | Real OSM Ankara parks, gardens, playgrounds, recreation grounds | PASS ($\ge 200$) |
| 3 | `transit_stop` | **500** | Real OSM Ankara EGO bus stops, Metro/Ankaray & rail stations | PASS ($\ge 200$) |
| 4 | `stakeholder_user` | **260** | KVKK-pseudonymized actors (180 Citizens, 25 Surveyors, 20 Planners, 35 Techs) | PASS ($\ge 200$) |
| 5 | `accessibility_audit` | **320** | Structured GNSS field accessibility audits (TS 9111 compliance) | PASS ($\ge 200$) |
| 6 | `citizen_report` | **300** | Geotagged citizen incident reports snapped to real park geometries | PASS ($\ge 200$) |
| 7 | `maintenance_action` | **240** | Municipal work orders (170 citizen-triggered + 70 audit-triggered) | PASS ($\ge 200$) |
| | **TOTAL** | **2,320** | **0 Foreign Key Violations** | **ALL 7 TABLES PASS** |

---

## 3. Executed Spatial & Analytical Queries (7 Use-Case Queries)

All 7 queries are documented in PostgreSQL/PostGIS SQL ([`database/03_queries_postgis.sql`](../database/03_queries_postgis.sql)) and executed reproducibly against `database/ankara_greenaccess.db` (`scripts/run_queries_and_maps.py`), producing verifiable CSV outputs in `outputs/queries/`.

### Query 1 (UC-06 / UN SDG 11.7.1) — District-Level Open Public Green Space Share & Per-Capita Metrics
*File:* [`outputs/queries/q1_sdg1171_district_summary.csv`](../outputs/queries/q1_sdg1171_district_summary.csv)

| District | Neighborhoods | Sample Pop. | Built-Up ($km^2$) | Free Parks | Total Green ($m^2$) | SDG 11.7.1 Green Share (%) | Green $m^2$/Capita | OSM Wheelchair Accessible (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Pursaklar** | 4 | 62,545 | 4.37 | 6 | 39,801.1 | 0.91% | **0.64** | 83.3% |
| **Mamak** | 27 | 431,422 | 33.93 | 22 | 501,755.0 | 1.48% | **1.16** | 45.5% |
| **Çankaya** | 93 | 1,245,847 | 120.52 | 98 | 1,526,781.1 | 1.27% | **1.23** | 80.6% |
| **Etimesgut** | 35 | 568,433 | 63.06 | 100 | 1,124,123.6 | 1.78% | **1.98** | 65.0% |
| **Keçiören** | 10 | 179,378 | 12.91 | 77 | 718,190.7 | 5.56% | **4.00** | 48.1% |
| **Sincan** | 11 | 193,944 | 14.84 | 23 | 820,907.6 | 5.53% | **4.23** | 52.2% |
| **Yenimahalle** | 30 | 451,233 | 40.56 | 53 | 2,094,872.3 | 5.16% | **4.64** | 60.4% |
| **Gölbaşı** | 13 | 121,184 | 18.60 | 14 | 649,101.9 | 3.49% | **5.36** | 64.3% |
| **Altındağ** | 27 | 328,635 | 30.23 | 31 | 2,641,813.2 | 8.74% | **8.04** | 48.4% |

**Initial Insight:** Within the 450-park spatial sample, **none of the 9 central districts meet the WHO ($9\text{ m}^2$) or Turkish Spatial Plans Regulation ($10\text{ m}^2$) per-capita thresholds**, echoing the acute urban deficit documented by Cimini et al. (2024). Critically, **quantity and inclusive quality diverge sharply**: Altındağ achieves the highest physical green share (8.74%, $8.04\text{ m}^2/\text{person}$) due to large legacy parks, yet only **48.4%** of its parks are wheelchair-accessible—whereas dense central Çankaya has lower per-capita green area ($1.23\text{ m}^2/\text{person}$) but the highest inclusive infrastructure readiness (**80.6%**).

---

### Query 2 (UC-06 / Spatial Equity) — Top High-Vulnerability "Green Space Desert" Neighborhoods
*File:* [`outputs/queries/q2_green_space_deserts.csv`](../outputs/queries/q2_green_space_deserts.csv)

Top 5 highest-priority underserved neighborhoods ranked by `Equity Priority Index = (elderly_pct + disabled_pct) * (10 - min(green_m2_per_capita, 10))`:
1. **Bademlidere Mahallesi (Çankaya)** — Pop: 10,943 | Vulnerability: 28.91% | Parks: 0 | Priority Index: **289.10**
2. **Mimar Sinan Mahallesi (Çankaya)** — Pop: 17,491 | Vulnerability: 28.24% | Parks: 0 | Priority Index: **282.40**
3. **Kızılay Mahallesi (Çankaya)** — Pop: 15,086 | Vulnerability: 27.85% | Parks: 0 | Priority Index: **278.50**
4. **Önder Mahallesi (Altındağ)** — Pop: 12,594 | Vulnerability: 27.50% | Parks: 0 | Priority Index: **275.00**
5. **Mebusevleri Mahallesi (Çankaya)** — Pop: 9,870 | Vulnerability: 27.44% | Parks: 0 | Priority Index: **274.40**

**Initial Insight:** Disaggregating SDG 11.7.1 to the *mahalle* level reveals severe intra-district inequity invisible in district averages: densely built central neighborhoods with aging populations (e.g., *Kızılay*, *Mebusevleri*, *Önder*) require targeted pocket-park acquisition and cross-neighborhood pedestrian corridors.

---

### Query 3 (UC-01 & UN SDG 11.2.1) — Multi-Modal Spatial Proximity (Transit Stops within 500 m of Major Parks)
*File:* [`outputs/queries/q3_multimodal_transit_500m.csv`](../outputs/queries/q3_multimodal_transit_500m.csv)

Using exact metric spatial proximity (`ST_DWithin(..., 500)` / Haversine meters), major city parks exhibit wide transit connectivity variation—for example:
- **Abdi İpekçi Parkı (Çankaya, 47,635 $m^2$):** 7 transit stops within 500 m (6 wheelchair-accessible; nearest stop **138.8 m**) → `HIGH_INCLUSIVE_TRANSIT`
- **Nursultan Nazarbayev Parkı (Keçiören, 91,175 $m^2$):** 5 transit stops within 500 m (4 wheelchair-accessible; nearest stop **132.4 m**) → `HIGH_INCLUSIVE_TRANSIT`

**Initial Insight:** Coupling SDG 11.7.1 with SDG 11.2.1 highlights which major recreational hubs are genuinely accessible to car-free residents and persons with disabilities, while flagging peripheral parks where adding a single accessible EGO bus stop unlocks city-wide equity.

---

### Query 4 (UC-03 / Cimini et al., 2024 Operationalization) — VGI (OSM) Tag Accuracy vs. GNSS Field Audits
*File:* [`outputs/queries/q4_vgi_vs_field_audit_gap.csv`](../outputs/queries/q4_vgi_vs_field_audit_gap.csv)

| District | Audited Parks | Compliant | Non-Compliant | OSM False-Positive Ramps | Mean Audit Score | Mean Slope (%) | Mean GNSS Acc. (m) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Çankaya** | 71 | 53 | 11 | 4 | **79.97** | 6.53% | 1.88 m |
| **Pursaklar** | 6 | 4 | 2 | 0 | **75.49** | 7.23% | 2.30 m |
| **Etimesgut** | 76 | 46 | 17 | 1 | **73.26** | 7.60% | 2.15 m |
| **Yenimahalle** | 40 | 22 | 8 | 2 | **71.96** | 8.12% | 2.22 m |
| **Gölbaşı** | 13 | 8 | 4 | 0 | **71.40** | 8.41% | 2.04 m |
| **Keçiören** | 54 | 23 | 22 | 5 | **64.78** | 8.39% | 2.16 m |
| **Sincan** | 18 | 6 | 6 | 2 | **64.66** | 8.13% | 1.91 m |
| **Mamak** | 16 | 7 | 6 | 2 | **64.42** | 8.56% | 2.33 m |
| **Altındağ** | 26 | 11 | 12 | 3 | **62.91** | 8.87% | 2.47 m |

**Initial Insight:** Field audits uncovered **19 OSM false-positive wheelchair ramps** (parks marked wheelchair-accessible in raw inventory but failing TS 9111 slope/ramp checks on-site—most frequently in Keçiören, Çankaya, and Altındağ). Moreover, five districts exhibit mean pathway slopes **above the TS 9111 8.0% legal limit** (e.g., Altındağ at 8.87% and Mamak at 8.56%), directly validating Cimini et al.'s (2024) conclusion that crowdsourced VGI must be augmented with structured field verification for trustworthy SDG 11.7.1 reporting.

---

### Query 5 (UC-01) — Citizen Inclusive Park Finder (Verified Compliant + Well-Lit + Accessible Transit)
*File:* [`outputs/queries/q5_citizen_inclusive_park_finder.csv`](../outputs/queries/q5_citizen_inclusive_park_finder.csv)

Top verified inclusive parks returned for residents seeking step-free, well-lit parks reachable via wheelchair-accessible transit within 500 m:
- **Kayalar Parkı** (*Karşıyaka Mah., Yenimahalle*): Score **98.2**, Canopy 70.8%, Lighting 5/5, Safety 5/5
- **Metro Parkı** (*Işınlar Mah., Yenimahalle*): Score **95.5**, 4 accessible transit stops within 500 m
- **Kemal Sunal Parkı**, **Yunus Emre Parkı** (*Bahçelievler*), & **Orhan Birgit Parkı** (*Çankaya*): Score **95.5**, 3 accessible transit stops each
- **Hanımeli Parkı** (*Korkutreis Mah., Çankaya*): Score **94.42**, **5 accessible transit stops** within 500 m
- **Ulus 100. Yıl Meydanı** (*Hacı Bayram Mah., Altındağ*): Score **94.42**, **4 accessible transit stops** within 500 m

---

### Query 6 (UC-02 & UC-04) — Active HIGH/CRITICAL Geotagged Citizen Reports Awaiting Resolution
*File:* [`outputs/queries/q6_active_critical_reports.csv`](../outputs/queries/q6_active_critical_reports.csv)

Surfaces 20 urgent unresolved `CRITICAL`/`HIGH` citizen reports—highlighting **4 unassigned `CRITICAL` tickets** (including `SURFACE_HAZARD` at *Şht. Jandarma Er Fatih Çaybaşı Parkı*, `BROKEN_LIGHTING` in Pursaklar, and `SURFACE_HAZARD` at *Aziz Özkan Parkı* in Keçiören) that immediately populate municipal dispatch queues without losing spatial context.

---

### Query 7 (UC-05 & Policy) — Maintenance Expenditure, Resolution Duration & Proactive vs. Reactive Split
*File:* [`outputs/queries/q7_maintenance_cost_efficiency.csv`](../outputs/queries/q7_maintenance_cost_efficiency.csv)

| Action Type | Total Actions | Citizen-Triggered | Audit-Triggered | Completed | Total Cost (TRY) | Avg Cost (TRY) | Avg Resolution (Days) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RAMP_INSTALLATION** | 91 | 29 | **62** | 54 | 4,549,943.35 | 49,999.38 | 18.9 d |
| **PATHWAY_RESURFACING** | 44 | 41 | 3 | 25 | 1,761,305.79 | 40,029.68 | 15.2 d |
| **PLAYGROUND_FIX** | 24 | 24 | 0 | 15 | 1,381,053.37 | 57,543.89 | 13.4 d |
| **LIGHTING_REPAIR** | 44 | 41 | 3 | 32 | 1,173,063.26 | 26,660.53 | 15.9 d |
| **SECURITY_UPGRADE** | 25 | 23 | 2 | 18 | 808,008.06 | 32,320.32 | 14.1 d |
| **CANOPY_CARE** | 12 | 12 | 0 | 6 | 207,237.71 | 17,269.81 | 14.5 d |

**Initial Insight:** Across **240 work orders totaling 9.88M TRY**, **68% of wheelchair ramp installations (62 of 91)** were triggered **proactively by GNSS field audits** rather than reactive citizen complaints. This empirically proves the ethical design principle from Week 1: proactive geomatics audits compensate for digital-divide underreporting and directly accelerate TS 9111 compliance in underserved neighborhoods.

---

## 4. Spatial Visualizations & GIS Outputs

### 4.1 Metropolitan Ankara Spatial Overview Map
![Ankara GreenAccess GIS Overview Map](../outputs/maps/map1_ankara_greenaccess_overview.png)

### 4.2 UN SDG 11.7.1 District Equity & VGI Verification Chart
![UN SDG 11.7.1 District Equity Chart](../outputs/maps/chart2_sdg1171_district_equity.png)

### 4.3 Municipal Maintenance Budget & Trigger Analysis
![Maintenance Budget Efficiency Chart](../outputs/maps/chart3_maintenance_budget_efficiency.png)

---

## 5. Overall Insights on Use & Applicability of the Design

1. **Direct Municipal Transferability:** Because the schema adheres strictly to PostgreSQL/PostGIS (`EPSG:4326`), OGC GeoPackage, and KVKK pseudonymization principles, Ankara Metropolitan Municipality (ABB) or any Turkish district municipality can deploy the exact DDL (`01_schema_postgis.sql`) and immediately ingest official cadastral polygons alongside OpenStreetMap layers.
2. **Closed-Loop SDG Governance:** Rather than computing UN SDG 11.7.1 once every five years in disconnected desktop GIS files, linking `green_space` → `accessibility_audit` → `citizen_report` → `maintenance_action` ensures that every completed ramp installation or lighting repair automatically updates neighborhood inclusivity metrics.
3. **Identified Limitations & Future Extensions (for Final Report):** Future iterations can integrate **OSRM / pgRouting street-network isochrones** (exact 400 m pedestrian road-network polygons instead of radial geodesic buffers), Sentinel-2 **NDVI canopy derivation**, and high-resolution TÜİK building-level population grids.
