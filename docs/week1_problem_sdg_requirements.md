# Week 1 Deliverable — Problem Definition, UN SDG Linkage, Scopus Literature Review, Legal/Ethical Analysis & Requirements I

**Course:** GMT 352 – Geographical Information Systems (Hacettepe University, Department of Geomatics Engineering)  
**Instructor:** Dr. Berk Anbaroğlu  
**Project Title:** **Ankara GreenAccess GIS** — *Urban Green Space Accessibility, Inclusivity & Maintenance Monitoring System*  
**Milestone:** Week 1 (8 December) — GitHub Repository Active, UN SDG Investigation, Problem Definition, Legal & Ethical Aspects, Requirements Ready – I

---

## 1. Problem Definition

Rapid urbanization, high-density infill development, and uneven municipal investment across metropolitan **Ankara, Turkey** have resulted in stark spatial disparities in citizens' access to safe, inclusive, and well-maintained urban green and open public spaces. While certain central neighborhoods (e.g., parts of Çankaya and Yenimahalle) benefit from abundant, well-lit parks and recreational corridors, densely populated districts (such as parts of Mamak, Altındağ, Keçiören, and Sincan) often fall below both the **World Health Organization (WHO)** minimum benchmark ($9\text{ m}^2$ of green space per capita) and the **Turkish Spatial Plans Construction Regulation (*Mekânsal Planlar Yapım Yönetmeliği*)** standard ($10\text{ m}^2$ of active green space per capita).

Even where parks physically exist on municipal maps, **physical presence does not guarantee inclusive usability**. Broken lighting, missing or steep wheelchair ramps, damaged playgrounds, poor maintenance, and disconnection from public transit stops routinely exclude older persons, women, children, and persons with disabilities. Meanwhile, existing geospatial records suffer from three systemic engineering bottlenecks:

1. **Fragmented & Inconsistent Spatial Data:** Volunteered Geographic Information (VGI) platforms such as OpenStreetMap (OSM) provide rich geometric coverage of Ankara's parks and transit stops, but suffer from semantic ambiguity and unverified accessibility attributes (e.g., missing `wheelchair` or `lit` tags).
2. **Disconnected Citizen Feedback & Municipal Maintenance:** Citizen complaints about park hazards or accessibility barriers are typically submitted as unstructured text without standardized spatial linkage to park geometries, audit histories, or work-order lifecycles.
3. **Lack of Continuous SDG Indicator Measurement:** Municipalities lack an integrated, spatially normalized relational database capable of automatically computing neighborhood-level **UN Sustainable Development Goal (SDG) 11.7.1** and **11.2.1** metrics disaggregated by accessibility compliance and demographic vulnerability.

**Complex Geospatial Engineering Process Proposed:**  
**Ankara GreenAccess GIS** is designed as an end-to-end geospatial engineering platform integrating real-life OpenStreetMap spatial layers (neighborhoods, green/open public spaces, and public transit stops), structured GNSS field accessibility audits conducted by geomatics engineers, geotagged citizen incident reporting, and municipal maintenance work-order tracking inside a PostGIS-compliant spatial database. The system transforms raw spatial geometries and operational events into continuously updated SDG 11.7.1 & 11.2.1 equity indicators and priority investment maps.

---

## 2. Investigation of UN Sustainable Development Goals (SDGs) & Indicator Linkage

### 2.1 Primary Alignment: UN SDG 11 — Sustainable Cities and Communities

- **SDG Target 11.7:** *"By 2030, provide universal access to safe, inclusive and accessible, green and public spaces, in particular for women and children, older persons and persons with disabilities."*
- **SDG Indicator 11.7.1:** *"Average share of the built-up area of cities that is open space for public use for all, by sex, age and persons with disabilities."*

According to the official **UN-Habitat SDG Indicator 11.7.1 Metadata**, measurement consists of two coupled geospatial components:

1. **Physical Share of Open Public Space (POPS):**
   $$\text{POPS}(\%) = \left( \frac{A_{\text{open\_public\_space}} + A_{\text{streets}}}{A_{\text{built\_up}}} \right) \times 100$$
   Within our system, the green/recreational open public space sub-component ($\text{OPS}_{\text{green}}$) is computed rigorously at the neighborhood scale:
   $$\text{Green\_OPS\_Share}_i(\%) = \left( \frac{\sum_{j \in i} A_{\text{green\_space}, j}}{A_{\text{built\_up}, i}} \right) \times 100$$

2. **Pedestrian Accessibility & Inclusivity Catchment (400 m UN-Habitat Standard / 300 m European Standard):**
   $$\text{Access\_Pop}_{11.7.1}(\%) = \left( \frac{\text{Population within } \le 400\text{ m of an Open Public Space}}{\text{Total Urban Population}} \right) \times 100$$

### 2.2 Secondary Supporting Alignments

- **SDG Target 11.2 / Indicator 11.2.1:** *"Proportion of population that has convenient access to public transport, by sex, age and persons with disabilities"* (operationalized via a **500 m** proximity standard between public transit stops and major public green spaces, enabling car-free access to city-scale parks).
- **SDG Target 13.1 (Climate Action):** Urban tree canopy cover (`canopy_cover_pct`) stored per park supports urban heat island (UHI) mitigation assessment across Ankara's dense built-up core.

### 2.3 How Ankara GreenAccess GIS Directly Contributes to Measuring SDG Indicators

| SDG Metric / Sub-Indicator | Database Entities & Spatial Operations Used | Analytical Value Added |
| :--- | :--- | :--- |
| **Green Space Share of Built-up Area (11.7.1a)** | `neighborhood.built_up_area_m2` + `SUM(green_space.area_m2)` | Identifies neighborhoods with critically low open-space ratios |
| **Per-Capita Green Space ($m^2/\text{person}$)** | `neighborhood.population` + `green_space.area_m2` | Benchmarks each mahalle against WHO ($9\text{ m}^2$) and Turkish Regulation ($10\text{ m}^2$) |
| **Inclusive Access Share (Disability / Age / Safety Disaggregation, 11.7.1b)** | `green_space` JOIN `accessibility_audit` + `neighborhood.elderly_pct`, `disabled_pct` | Distinguishes *nominal* green space from *verified inclusive* green space (wheelchair ramps, lighting, safe pathways) |
| **400 m / 300 m Spatial Catchment & Transit Integration (11.7.1 + 11.2.1)** | PostGIS `ST_DWithin` / metric spatial distance between `green_space`, `neighborhood`, and `transit_stop` | Measures multi-modal access to parks and flags "Transit-Isolated Parks" and "Green Space Deserts" |
| **Maintenance Responsiveness & Equity** | `citizen_report` + `maintenance_action` + `neighborhood` | Tracks whether repairs in high-vulnerability neighborhoods receive equitable municipal response times |

---

## 3. Scopus-Indexed Academic Literature Review & Design Integration

### 3.1 Selected Scopus-Indexed Paper

- **Citation:** Cimini, A., De Fioravante, P., Marinosci, I., Congedo, L., Cipriano, P., Dazzi, L., Marchetti, M., Scarascia Mugnozza, G., & Munafò, M. (2024). *Green Urban Public Spaces Accessibility: A Spatial Analysis for the Urban Area of the 14 Italian Metropolitan Cities Based on SDG Methodology*. **Land**, 13(12), 2174.
- **DOI:** [https://doi.org/10.3390/land13122174](https://doi.org/10.3390/land13122174)
- **Indexing:** Indexed in **Scopus** (MDPI *Land*, Q2/Q1 in Geography, Planning and Development & Environmental Studies).

### 3.2 Summary of Paper Methodology and Key Findings

Cimini et al. (2024) conducted a large-scale geospatial assessment of pedestrian accessibility to Green Urban Public Spaces (GUPS) across **14 Italian metropolitan cities** grounded in **UN SDG Target 11.7**, Eurostat's **DEGURBA** urban delineation framework, and the European Union's **Nature Restoration Law (NRL)**. Key methodological aspects and findings include:

1. **Multi-Source Spatial Comparison (OSM vs. Institutional Data):** The authors systematically evaluated crowdsourced **OpenStreetMap (OSM)** data against authoritative **Copernicus Urban Atlas** layers using GIS network analysis and strict walking-distance thresholds (**300 m**, complementing UN-Habitat's **400 m** standard).
2. **Severe Accessibility Deficit:** Across the 14 metropolitan areas, **fewer than 30%** of urban residents lived within a 300 m walking distance of a public green space according to OSM data—and **fewer than 20%** (less than 1 in 5 residents) met the threshold when measured with stricter institutional Urban Atlas data.
3. **The VGI Semantic & Completeness Gap:** A core scientific finding of the paper is that OSM captures fine-grained neighborhood pocket parks missed by coarse institutional maps, **yet suffers from inconsistent semantic tagging** (e.g., unclear distinction between publicly accessible parks vs. private/restricted green areas, and missing quality/barrier attributes). Conversely, institutional datasets are semantically standardized but temporally outdated and omit smaller local spaces.

*(Supporting National Literature Context: Tekin, S., Ergüç, B., & Öz, S. (2022), "Açık Veri ve Coğrafi Bilgi Sistemleri Kullanarak Türkiye için Sürdürülebilir Kalkınma Göstergeleri Tahmini," İstatistik Araştırma Dergisi 12(1), similarly demonstrated the feasibility and calibration challenges of combining open geospatial datasets with GIS workflows to estimate SDG 11.7.1 and 11.2.1 across Turkish cities including Ankara.)*

### 3.3 How the Findings from Cimini et al. (2024) Directly Shaped Our System Design

Rather than treating Cimini et al. (2024) as passive background reading, five concrete architectural decisions in **Ankara GreenAccess GIS** directly resolve the limitations identified in the study:

| Finding / Gap Identified in Cimini et al. (2024) | Concrete Architectural Implementation in Our Design |
| :--- | :--- |
| **1. OSM vs. Institutional Data Discrepancy** | Every record in `green_space` and `transit_stop` preserves provenance (`osm_id`, `data_source`, `verification_status`), allowing analysts to compare raw OSM coverage against field-verified municipal records. |
| **2. Semantic Ambiguity of "Public Green Space"** | Standardized controlled vocabulary (`green_category`: `park`, `garden`, `playground`, `recreation_ground`, `nature_reserve`) plus explicit `is_public_free` boolean attribute to exclude restricted/fee-gated parcels from SDG 11.7.1 calculations. |
| **3. Physical Proximity Does Not Equal Inclusive Usability** | Dedicated `accessibility_audit` entity recording field-measured `wheelchair_ramp_ok`, `lighting_score`, `pathway_slope_pct`, `safety_score`, and `gnss_accuracy_m` so SDG 11.7.1 can be disaggregated for elderly and disabled populations. |
| **4. Dual Proximity Benchmarks (300 m vs. 400 m / 500 m)** | Spatial queries evaluate multi-threshold proximity (300 m / 400 m pedestrian catchments and 500 m transit-to-park integration) in metric coordinates (ITRF96 / UTM / Haversine-calibrated meters). |
| **5. Static Snapshot Limitation** | Addition of `citizen_report` and `maintenance_action` operational tables turns SDG 11.7.1 monitoring from a one-time static audit into a continuous, closed-loop geospatial engineering process. |

---

## 4. Legal and Ethical Aspects

### 4.1 Legal Requirements & Regulatory Compliance

1. **Personal Data Protection Law — KVKK (Law No. 6698, Turkey) & GDPR Alignment:**
   - Citizen reporters and municipal staff are personal data subjects under KVKK.
   - **Compliance by Design:** The `stakeholder_user` table enforces **data minimization and pseudonymization**—storing system-generated anonymized user codes (`user_code`) and role/unit metadata without collecting National ID numbers (*T.C. Kimlik No*), home street addresses, or phone numbers.
   - Explicit user consent is required before capturing GPS coordinates for geotagged `citizen_report` submissions, with defined data retention and right-to-erasure workflows.
2. **National Geographical Information Systems Legislation (Presidential Decree No. 49 & Law No. 7221 — TUCBS):**
   - Public geospatial datasets in Turkey must align with **TUCBS (*Türkiye Ulusal Coğrafi Bilgi Sistemi*)** interoperability standards and metadata conventions.
   - Coordinate Reference Systems follow national geodetic practice: **WGS84 (EPSG:4326)** for interoperable web/OSM exchange and **ITRF96 / TM33 (EPSG:5255)** or **UTM Zone 36N (EPSG:32636)** for accurate metric area ($m^2$) and distance ($m$) computations in Ankara.
3. **Open Data Licensing (OpenStreetMap ODbL 1.0):**
   - Real-life base geometries for Ankara's neighborhoods, parks, and transit stops are sourced from OpenStreetMap under the **Open Database License (ODbL 1.0)**; full attribution (`© OpenStreetMap contributors`) is maintained in metadata and map outputs, and derived open datasets preserve share-alike compatibility.
4. **Accessibility & Urban Planning Legislation:**
   - Field audit thresholds align with **Law No. 5378 on Persons with Disabilities (*Engelliler Hakkında Kanun*)**, **TS 9111** (urban accessibility design standards, e.g., ramp slope $\le 8\%$), and the **Spatial Plans Construction Regulation (*Mekânsal Planlar Yapım Yönetmeliği*)** ($10\text{ m}^2/\text{person}$ active green space benchmark).

### 4.2 Ethical Principles (GISCI Code of Ethics & Geospatial Responsibility)

1. **Preventing Digital Divide & Participation Bias:** Relying solely on smartphone-based citizen reporting creates structural inequity—affluent, younger, digitally active neighborhoods (e.g., Çankaya) generate far more reports than lower-income or older-demographic areas. Our system ethically mitigates this by combining citizen crowdsourcing with **proactive, equity-weighted field audits** scheduled by vulnerability index (`elderly_pct`, `disabled_pct`, low per-capita green space).
2. **Geoprivacy & Spatial Anonymization:** Citizen report coordinates are constrained to **public park boundaries** (`green_space_id`), preventing inference of private residential locations or daily movement trajectories of individual citizens.
3. **Transparency & Positional Uncertainty Disclosure:** Crowdsourced VGI geometries and field GNSS measurements carry different positional accuracies. Every audit records `gnss_accuracy_m` and every spatial feature records `data_source`, preventing misleading precision in policy decisions.
4. **Human-in-the-Loop Accountability:** Incident prioritization and work-order rejection cannot be executed purely by automated scripts; qualified municipal staff verify reports and document resolution reasons transparently.

---

## 5. Mini-World Definition

The **mini-world** of **Ankara GreenAccess GIS** represents the metropolitan urban fabric of **Ankara, Turkey** (spanning 9 central metropolitan districts: *Çankaya, Yenimahalle, Keçiören, Mamak, Altındağ, Etimesgut, Sincan, Gölbaşı, and Pursaklar*). Within this bounded spatial and operational domain:

- The city is partitioned into administrative **Neighborhoods (`neighborhood`)**, each characterized by a geographic location/extent, built-up surface area, resident population, and demographic vulnerability shares (children, older persons, persons with disabilities).
- Inside these neighborhoods lie publicly accessible **Green & Open Public Spaces (`green_space`)**—parks, gardens, playgrounds, recreation grounds, and urban nature reserves—imported from OpenStreetMap and enriched with physical area, tree canopy cover, and accessibility attributes.
- **Public Transit Stops (`transit_stop`)**—EGO bus stops, Metro/Ankaray rail stations, and tram/platform nodes—provide multi-modal access to neighborhoods and nearby green spaces.
- Multiple groups of **Stakeholders (`stakeholder_user`)** interact with the system: Citizens, Geomatics Field Surveyors, Urban Planners/GIS Analysts, and Municipal Maintenance Technicians.
- Geomatics Field Surveyors periodically perform standardized **Accessibility Audits (`accessibility_audit`)** on green spaces using GNSS-enabled devices to verify physical accessibility, lighting, slope compliance, and safety.
- Citizens submit geotagged **Citizen Reports (`citizen_report`)** documenting accessibility barriers, broken lighting, vandalism, or maintenance needs inside specific green spaces.
- Verified citizen reports and failed audit findings trigger **Maintenance Actions (`maintenance_action`)** dispatched to municipal crews, tracking intervention type, cost, schedule, and completion status to close the urban management loop.

---

## 6. System Requirements – I (Foundational Requirements)

### 6.1 Functional Requirements (High-Level)
- **FR-01 (Spatial Inventory Management):** The system shall store, validate, and update vector geospatial inventories of Ankara neighborhoods, urban green spaces, and public transit stops linked to real-life OpenStreetMap identifiers.
- **FR-02 (SDG 11.7.1 Indicator Computation):** The system shall compute neighborhood- and district-level green space share of built-up area, per-capita green space ($m^2/\text{person}$), and verified inclusive green space ratios.
- **FR-03 (Multi-Modal Proximity Analysis):** The system shall evaluate pedestrian proximity between green spaces, neighborhoods, and public transit stops at 300 m, 400 m, and 500 m spatial thresholds.
- **FR-04 (Structured Field Accessibility Auditing):** Field surveyors shall record GNSS-tagged standardized accessibility audits (wheelchair ramps, pathway slopes, lighting, safety, canopy condition) for any green space.
- **FR-05 (Geotagged Citizen Incident Reporting):** Citizens shall submit categorized, geotagged accessibility or maintenance incident reports linked to a specific green space and track report lifecycle status.
- **FR-06 (Maintenance Work-Order Lifecycle):** Municipal coordinators and technicians shall convert verified reports or low-scoring audits into maintenance actions, recording assigned technician, intervention type, cost, and resolution timestamp.

### 6.2 Spatial & Data Requirements
- **SR-01 (CRS & Geodetic Accuracy):** All spatial geometries shall be stored in WGS84 (`EPSG:4326`) with metric calculations (areas in $m^2$, distances in $m$) performed using geodetic/projected transformations (`EPSG:5255` / `EPSG:32636` or PostGIS `geography` type).
- **SR-02 (Referential & Topological Integrity):** Every green space and transit stop shall reference a valid neighborhood; every audit and report shall reference a valid green space and stakeholder; spatial indexes (GIST / R-Tree) shall accelerate spatial predicates.
- **SR-03 (Data Provenance):** Real-life OSM records shall retain original `osm_id` and attribution metadata alongside audit verification status.

### 6.3 Non-Functional Requirements
- **NFR-01 (Privacy & KVKK Compliance):** No direct personally identifiable information (PII) such as National ID or home address shall be stored in operational spatial tables.
- **NFR-02 (Reproducibility & Open Standards):** Database schemas and queries shall comply with standard PostgreSQL/PostGIS SQL and OGC Simple Features (WKT/GeoJSON/GeoPackage) specifications.
- **NFR-03 (Scalability & Performance):** Spatial queries across $\ge 200$ rows per entity table (and scaling to city-wide metropolitan datasets of 10,000+ features) shall execute cleanly using indexed joins and spatial bounding filters.
