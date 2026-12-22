# Week 2 Deliverable — Requirements II, Stakeholders (Actors) & System Design Diagrams

**Course:** GMT 352 – Geographical Information Systems (Hacettepe University, Department of Geomatics Engineering)  
**Instructor:** Dr. Berk Anbaroğlu  
**Project Title:** **Ankara GreenAccess GIS**  
**Milestone:** Week 2 (15 December) — Requirements Ready – II, Stakeholders/Actors Definition, ER Diagram (7 Entities) & Three Additional UML Design Diagrams

---

## 1. Stakeholders (Actors) and How the System Serves Them

A complex geospatial engineering process succeeds only when it directly serves the distinct decision-making and operational workflows of its stakeholders. **Ankara GreenAccess GIS** serves **five core stakeholder groups** (four internal/operational database actor roles plus one executive policy-reporting actor):

| Stakeholder / Actor | Real-World Counterpart in Ankara | Primary Goals & Needs | How Ankara GreenAccess GIS Serves Them |
| :--- | :--- | :--- | :--- |
| **1. Citizens (including Vulnerable Groups: Elderly, Parents, Persons with Disabilities)** | Residents of Ankara's 9 central metropolitan districts | Find nearby safe, wheelchair-accessible, well-lit parks reachable by foot or EGO transit; report broken infrastructure or accessibility barriers | Provides spatial search for verified accessible parks within 300 m–400 m; accepts KVKK-compliant geotagged incident reports linked to park geometries; tracks repair status transparently |
| **2. Geomatics Field Surveyors** | Geomatics engineers & GIS technicians at Ankara Metropolitan Municipality (ABB) / district municipalities | Validate unverified OpenStreetMap park tags on-site; measure ramp slopes (TS 9111), lighting quality, safety, and GNSS positional accuracy | Mobile-ready structured `accessibility_audit` schema storing quantitative scores, boolean compliance flags, and `gnss_accuracy_m` metadata; automatically updates park verification status |
| **3. Urban Planners & Municipal GIS Analysts** | ABB Department of Urban Planning / Park & Gardens Directorate | Compute UN SDG 11.7.1 & 11.2.1 indicators; detect "green space deserts" and high-vulnerability underserved neighborhoods; prioritize capital budgets | Executes PostGIS/SQL spatial queries calculating per-capita green space, built-up open space ratio, 400 m/500 m transit-park connectivity, and equity-weighted priority rankings |
| **4. Municipal Maintenance Technicians** | ABB & District Park Maintenance Crews | Receive prioritized, spatially precise work orders instead of vague text complaints; log repair costs and completion timestamps | Dispatches structured `maintenance_action` work orders linked to exact park locations, triggering citizen reports or failed audits, and closing the ticket lifecycle upon verification |
| **5. Policy Makers & SDG Reporters** | Municipal Decision-Makers, TÜİK & UN-Habitat Focal Points | Track progress toward 2030 UN SDG Target 11.7, Turkish Spatial Plans standard ($10\text{ m}^2/\text{person}$), and municipal budget efficiency | Delivers reproducible neighborhood- and district-level SDG dashboards, cost-per-intervention summaries, and open-data-compliant GIS maps |

---

## 2. Requirements Ready – II (Detailed Use-Case & System Specifications)

Building on Week 1's foundational Requirements – I, the following detailed operational and design specifications bridge the stakeholders to the database schema and UML diagrams:

- **UC-01 — Search Verified Accessible Green Spaces:** Given a resident's neighborhood or coordinates and accessibility filters (wheelchair access, lighting, transit stop within 500 m), return ranked green spaces with distance and latest audit score.
- **UC-02 — Submit Geotagged Accessibility / Hazard Report:** A Citizen submits an issue category, severity level, description, and GPS point; the system validates spatial containment/proximity to a `green_space`, creates a `citizen_report` (`SUBMITTED`), and checks for duplicate active reports.
- **UC-03 — Conduct GNSS Field Accessibility Audit:** A Geomatics Field Surveyor inspects a `green_space`, uploads TS 9111 ramp compliance, slope percentage, lighting/safety scores, and GNSS accuracy; the system calculates `overall_accessibility_score`, sets `compliance_status`, and updates `green_space.data_source` to `OSM_VERIFIED`.
- **UC-04 — Verify Report & Dispatch Maintenance Work Order:** An Urban Planner / Coordinator reviews submitted citizen reports or `NON_COMPLIANT` audits, updates report status to `VERIFIED`, and instantiates a `maintenance_action` assigned to a `MAINTENANCE_TECH`.
- **UC-05 — Execute & Complete Maintenance Intervention:** A Maintenance Technician updates `work_status` (`SCHEDULED` → `IN_PROGRESS` → `COMPLETED` → `VERIFIED`), logs `cost_try` and `completed_at`, and closes the linked `citizen_report` as `RESOLVED`.
- **UC-06 — Compute UN SDG 11.7.1 & 11.2.1 Equity Indicators:** An Urban Planner or Policy Maker runs spatial SQL analytics combining `neighborhood`, `green_space`, `transit_stop`, and `accessibility_audit` to identify underserved neighborhoods, transit-isolated parks, and maintenance equity gaps.

### Data Quality & Normalization Rules
1. All tables satisfy **Third Normal Form (3NF)**: non-key attributes depend solely on their primary keys; spatial features are cleanly separated into administrative (`neighborhood`), green infrastructure (`green_space`), transit (`transit_stop`), actors (`stakeholder_user`), inspections (`accessibility_audit`), crowdsourced incidents (`citizen_report`), and operational interventions (`maintenance_action`).
2. **Spatial Reference Integrity:** Geometries are stored in `EPSG:4326` (WGS84) with projected/geodetic metric calculations (`EPSG:5255` / `EPSG:32636` or `geography` casts) for exact area ($m^2$) and buffer distances ($300\text{ m}, 400\text{ m}, 500\text{ m}$).
3. **Domain Constraints:** `CHECK` constraints enforce valid score bounds (`1–5`), non-negative areas/populations/costs, and controlled enumerations for `green_category`, `role`, `severity_level`, `status`, and `compliance_status`.

---

## 3. Entity–Relationship (ER) Diagram (7 Entities)

Our conceptual and logical database design models **7 core entities** (exceeding the minimum 5-entity requirement):

1. `NEIGHBORHOOD` (Administrative spatial unit with demographics & built-up area)
2. `GREEN_SPACE` (Real OSM urban parks/gardens/playgrounds with area & accessibility attributes)
3. `TRANSIT_STOP` (Real OSM EGO bus/metro/tram nodes supporting SDG 11.2.1 integration)
4. `STAKEHOLDER_USER` (KVKK-compliant pseudonymized actors)
5. `ACCESSIBILITY_AUDIT` (GNSS field inspection records resolving OSM VGI ambiguity)
6. `CITIZEN_REPORT` (Geotagged citizen barrier/hazard reports)
7. `MAINTENANCE_ACTION` (Municipal work orders & repair cost tracking)

![Entity-Relationship Diagram](../diagrams/er_diagram.png)

*(Vector version: [er_diagram.svg](../diagrams/er_diagram.svg) | Mermaid source: [er_diagram.mmd](../diagrams/source/er_diagram.mmd))*

---

## 4. Three Additional UML Design Diagrams

Following the GMT 352 project guidelines, three complementary UML diagrams support the ER model from structural, functional, and behavioral perspectives:

### 4.1 Class Diagram (Structural / Object-Oriented View)

Models static object types, attributes, methods, and UML relationships:
- **Inheritance (`IS-A`):** `Citizen`, `FieldSurveyor`, `UrbanPlanner`, and `MaintenanceTechnician` inherit from abstract/base class `StakeholderUser`.
- **Aggregation (`HAS`):** `Neighborhood` aggregates `GreenSpace` and `TransitStop` spatial features.
- **Association:** `GreenSpace` associates with `AccessibilityAudit`, `CitizenReport`, and `MaintenanceAction`; `SDGIndicatorEngine` computes city-wide 11.7.1 and 11.2.1 metrics across spatial classes.

![Class Diagram](../diagrams/class_diagram.png)

*(Vector version: [class_diagram.svg](../diagrams/class_diagram.svg) | Mermaid source: [class_diagram.mmd](../diagrams/source/class_diagram.mmd))*

### 4.2 Use-Case Diagram (Functional View)

Maps the five external actors (**Citizen**, **Field Surveyor**, **Urban Planner / GIS Analyst**, **Maintenance Technician**, and **Policy Maker / UN Reporter**) to system functionalities within the **Ankara GreenAccess GIS** boundary, explicitly illustrating `<<include>>` (mandatory sub-workflows such as *Validate Spatial Geometry & KVKK Consent* and *Compute Spatial Proximity Buffer*) and `<<extend>>` (conditional flows such as *Trigger Priority Work Order* when an audit fails or a report is critical).

![Use-Case Diagram](../diagrams/use_case_diagram.png)

*(Vector version: [use_case_diagram.svg](../diagrams/use_case_diagram.svg) | Mermaid source: [use_case_diagram.mmd](../diagrams/source/use_case_diagram.mmd))*

### 4.3 Sequence Diagram (Behavioral / Time-Ordered Interaction View)

Illustrates the end-to-end time-ordered object interaction for the core **Geotagged Citizen Accessibility Report & Maintenance Dispatch** use case (`UC-02` → `UC-04` → `UC-06`), including an explicit UML `alt` combined fragment handling both valid spatial containment (`[inside/within 50m of green space]`) and spatial validation failure (`[outside any mapped green space]`), followed by database persistence, work-order dispatch, and SDG indicator cache refresh.

![Sequence Diagram](../diagrams/sequence_diagram.png)

*(Vector version: [sequence_diagram.svg](../diagrams/sequence_diagram.svg) | Mermaid source: [sequence_diagram.mmd](../diagrams/source/sequence_diagram.mmd))*
