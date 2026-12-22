# Ankara GreenAccess GIS — GMT 352 Final Project

**Hacettepe University — Faculty of Engineering — Department of Geomatics Engineering**  
**Course:** GMT 352 – Geographical Information Systems  
**Instructor:** Dr. Berk Anbaroğlu  
**Project Focus:** Complex Geospatial Engineering Process for Monitoring Urban Green Space Accessibility, Inclusivity & Maintenance in Metropolitan Ankara (Aligned with **UN SDG 11 — Target 11.7 / Indicator 11.7.1 & Target 11.2 / Indicator 11.2.1**)

---

## Project Schedule & Deliverables Tracker (W1–W3 Complete)

| Milestone | Date | Deliverable Scope | Status & Files |
| :--- | :---: | :--- | :--- |
| **Week 1 (W1)** | 8 Dec | Active GitHub repository, UN SDG investigation & indicator linkage, Scopus paper review, problem definition, legal/ethical aspects, mini-world, Requirements – I | **Completed** → [`docs/week1_problem_sdg_requirements.md`](docs/week1_problem_sdg_requirements.md) |
| **Week 2 (W2)** | 15 Dec | Requirements – II, Stakeholders/Actors analysis, **ER Diagram (7 entities)**, and **3 UML Design Diagrams** (Class, Use-Case, Sequence) | **Completed** → [`docs/week2_stakeholders_and_design.md`](docs/week2_stakeholders_and_design.md) & [`diagrams/`](diagrams/) |
| **Week 3 (W3)** | 22 Dec | Real-life Ankara **OpenStreetMap** dataset integration, Spatial Database Realisation (**2,320 rows; $\ge 240$ rows in every table**), **7 Spatial SQL Queries**, GeoPackage & GIS Maps | **Completed** → [`docs/week3_database_and_queries.md`](docs/week3_database_and_queries.md), [`database/`](database/), [`outputs/`](outputs/) |
| **Final Report (F)** | 27 Dec | Final Report (max 10 pages) uploaded to HADI | Ready to compile from W1–W3 artifacts |

---

## System Overview & Key Highlights

- **UN SDG Mathematical Linkage:** Operationalizes **UN-Habitat SDG Indicator 11.7.1** (*Open Public Space Share of Built-Up Area* + *Per-Capita Green Space* benchmarked against WHO $9\text{ m}^2$ and Turkish Regulation $10\text{ m}^2$, disaggregated by disability/age/lighting compliance) alongside **SDG Indicator 11.2.1** (500 m multi-modal public transit integration).
- **Scopus-Indexed Literature Integration:** Directly incorporates findings from **Cimini et al. (2024)** (*"Green Urban Public Spaces Accessibility: A Spatial Analysis for the Urban Area of the 14 Italian Metropolitan Cities Based on SDG Methodology"*, **Land**, 13(12):2174, DOI: [`10.3390/land13122174`](https://doi.org/10.3390/land13122174)) by pairing real OpenStreetMap VGI geometries with structured GNSS `accessibility_audit` records to detect and correct OSM accessibility false positives.
- **Legal & Ethical Compliance by Design:** Adheres to **KVKK (Law No. 6698)** via pseudonymized user codes and park-snapped report coordinates, **TUCBS / Presidential Decree No. 49** spatial standards (`EPSG:4326` + metric calculations), **TS 9111** accessibility slope rules ($\le 8\%$), **OSM ODbL 1.0**, and **GISCI Code of Ethics**.
- **Real-Life Ankara Geospatial Datasets:** Integrates **250 real Ankara neighborhoods**, **450 real Ankara parks/gardens/playgrounds**, and **500 real EGO/Metro/Rail transit stops** fetched from OpenStreetMap via Overpass API, plus **1,120 operational records** across 4 transactional tables (**2,320 total rows, 0 FK errors**).

---

## Repository Structure

```text
gmt352-ankara-greenaccess-gis/
├── README.md                                  # Project overview & reproduction instructions
├── docs/
│   ├── week1_problem_sdg_requirements.md      # W1: Problem, UN SDGs, Scopus paper, Legal/Ethical, Req-I
│   ├── week2_stakeholders_and_design.md       # W2: Stakeholders, Req-II, ER & UML diagram explanations
│   └── week3_database_and_queries.md          # W3: Real dataset ETL, DB summary, 7 queries & insights
├── diagrams/
│   ├── er_diagram.{png,svg}                   # 7-Entity ER Diagram (3NF + PostGIS geometry)
│   ├── class_diagram.{png,svg}                # UML Class Diagram (Association, Inheritance, Aggregation)
│   ├── use_case_diagram.{png,svg}             # UML Use-Case Diagram (Actors, <<include>>, <<extend>>)
│   ├── sequence_diagram.{png,svg}             # UML Sequence Diagram (with Spatial Validation alt block)
│   └── source/*.mmd                           # Editable Mermaid source files for all 4 diagrams
├── data/
│   ├── raw/                                   # Raw OpenStreetMap JSON extracts for metropolitan Ankara
│   └── processed/
│       ├── ankara_greenaccess.gpkg            # OGC GeoPackage (QGIS-ready vector layers, EPSG:4326)
│       └── *.csv                              # Clean CSV exports for all 7 normalized tables
├── database/
│   ├── 01_schema_postgis.sql                  # PostgreSQL + PostGIS DDL (tables, constraints, GIST indexes)
│   ├── 02_seed_data_postgis.sql               # Reproducible PostGIS INSERT script (2,320 records)
│   ├── 03_queries_postgis.sql                 # 7 Spatial & Analytical SQL Queries (SDG 11.7.1 & 11.2.1)
│   └── ankara_greenaccess.db                  # Executable SQLite spatial database (verified 0 FK errors)
├── scripts/
│   ├── fetch_osm_ankara.py                    # Overpass API fetcher for real Ankara OSM layers
│   ├── generate_uml_diagrams.py               # Publication-grade 300 DPI PNG + SVG UML renderer
│   ├── build_database.py                      # Deterministic ETL -> SQLite + PostGIS SQL + GeoPackage
│   └── run_queries_and_maps.py                # Executes all 7 queries -> CSVs + 3 GIS maps/charts
└── outputs/
    ├── queries/q1..q7_*.csv                   # Verified tabular results of all 7 SQL queries
    └── maps/
        ├── map1_ankara_greenaccess_overview.png
        ├── chart2_sdg1171_district_equity.png
        └── chart3_maintenance_budget_efficiency.png
```

---

## Quick Visual Preview

### Entity–Relationship Diagram (7 Entities)
![ER Diagram](diagrams/er_diagram.png)

### Metropolitan Ankara Spatial Analysis Map
![Ankara Overview Map](outputs/maps/map1_ankara_greenaccess_overview.png)

---

## Reproducibility Instructions

### Option A — Run Locally with Python & SQLite (Zero External Server Setup)
```bash
# 1. Rebuild database, PostGIS SQL seed, and QGIS GeoPackage from raw OSM data
python scripts/build_database.py

# 2. Execute all 7 spatial SQL queries and regenerate maps/charts
python scripts/run_queries_and_maps.py

# 3. Re-render all 4 ER & UML diagrams (PNG + SVG)
python scripts/generate_uml_diagrams.py
```

### Option B — Deploy Directly into PostgreSQL + PostGIS
```bash
createdb ankara_greenaccess
psql -d ankara_greenaccess -f database/01_schema_postgis.sql
psql -d ankara_greenaccess -f database/02_seed_data_postgis.sql
psql -d ankara_greenaccess -f database/03_queries_postgis.sql
```

---

## Attribution & License
- Map & spatial base data: `© OpenStreetMap contributors` (available under the Open Database License — ODbL 1.0).
- Academic project developed for **GMT 352 Geographical Information Systems**, Hacettepe University Department of Geomatics Engineering.
