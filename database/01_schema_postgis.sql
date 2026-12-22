-- ============================================================================
-- GMT 352 Geographical Information Systems — Final Project
-- Project: Ankara GreenAccess GIS (UN SDG 11.7.1 & 11.2.1 Monitoring)
-- File: 01_schema_postgis.sql
-- Target DBMS: PostgreSQL 15/16 + PostGIS 3.x (EPSG:4326 WGS84)
-- Normalization: Third Normal Form (3NF) across 7 core spatial/operational entities
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS postgis;

DROP TABLE IF EXISTS maintenance_action CASCADE;
DROP TABLE IF EXISTS citizen_report CASCADE;
DROP TABLE IF EXISTS accessibility_audit CASCADE;
DROP TABLE IF EXISTS stakeholder_user CASCADE;
DROP TABLE IF EXISTS transit_stop CASCADE;
DROP TABLE IF EXISTS green_space CASCADE;
DROP TABLE IF EXISTS neighborhood CASCADE;

-- ----------------------------------------------------------------------------
-- 1. NEIGHBORHOOD (Administrative Urban Units — Real OSM Ankara Mahalleler)
-- ----------------------------------------------------------------------------
CREATE TABLE neighborhood (
    neighborhood_id     INTEGER PRIMARY KEY,
    osm_id              BIGINT UNIQUE,
    name                VARCHAR(120) NOT NULL,
    district_name       VARCHAR(60) NOT NULL,
    population          INTEGER NOT NULL CHECK (population > 0),
    built_up_area_m2    DOUBLE PRECISION NOT NULL CHECK (built_up_area_m2 > 0),
    elderly_pct         NUMERIC(5,2) NOT NULL CHECK (elderly_pct BETWEEN 0 AND 100),
    child_pct           NUMERIC(5,2) NOT NULL CHECK (child_pct BETWEEN 0 AND 100),
    disabled_pct        NUMERIC(5,2) NOT NULL CHECK (disabled_pct BETWEEN 0 AND 100),
    centroid_lat        DOUBLE PRECISION NOT NULL CHECK (centroid_lat BETWEEN 39.5 AND 40.5),
    centroid_lon        DOUBLE PRECISION NOT NULL CHECK (centroid_lon BETWEEN 32.0 AND 33.5),
    geom                GEOMETRY(Point, 4326) NOT NULL
);

-- ----------------------------------------------------------------------------
-- 2. GREEN_SPACE (Real OSM Ankara Parks, Gardens, Playgrounds, Rec Grounds)
-- ----------------------------------------------------------------------------
CREATE TABLE green_space (
    green_space_id          INTEGER PRIMARY KEY,
    osm_id                  BIGINT UNIQUE,
    name                    VARCHAR(160) NOT NULL,
    green_category          VARCHAR(40) NOT NULL CHECK (
        green_category IN ('park', 'garden', 'playground', 'recreation_ground', 'nature_reserve')
    ),
    neighborhood_id         INTEGER NOT NULL REFERENCES neighborhood(neighborhood_id) ON DELETE RESTRICT,
    area_m2                 DOUBLE PRECISION NOT NULL CHECK (area_m2 > 0),
    is_public_free          BOOLEAN NOT NULL DEFAULT TRUE,
    wheelchair_accessible   BOOLEAN NOT NULL DEFAULT FALSE,
    has_lighting            BOOLEAN NOT NULL DEFAULT FALSE,
    canopy_cover_pct        NUMERIC(5,2) NOT NULL CHECK (canopy_cover_pct BETWEEN 0 AND 100),
    data_source             VARCHAR(40) NOT NULL CHECK (
        data_source IN ('OSM_VERIFIED', 'OSM_RAW', 'MUNICIPAL_SURVEY')
    ),
    latitude                DOUBLE PRECISION NOT NULL,
    longitude               DOUBLE PRECISION NOT NULL,
    geom                    GEOMETRY(Point, 4326) NOT NULL
);

-- ----------------------------------------------------------------------------
-- 3. TRANSIT_STOP (Real OSM Ankara Bus, Metro, Tram & Rail Nodes — SDG 11.2.1)
-- ----------------------------------------------------------------------------
CREATE TABLE transit_stop (
    transit_stop_id         INTEGER PRIMARY KEY,
    osm_id                  BIGINT UNIQUE,
    stop_name               VARCHAR(160) NOT NULL,
    transit_type            VARCHAR(30) NOT NULL CHECK (
        transit_type IN ('bus_stop', 'metro_station', 'tram_stop', 'rail_station')
    ),
    neighborhood_id         INTEGER NOT NULL REFERENCES neighborhood(neighborhood_id) ON DELETE RESTRICT,
    wheelchair_boarding     BOOLEAN NOT NULL DEFAULT FALSE,
    operator_name           VARCHAR(80) NOT NULL DEFAULT 'EGO Genel Müdürlüğü',
    latitude                DOUBLE PRECISION NOT NULL,
    longitude               DOUBLE PRECISION NOT NULL,
    geom                    GEOMETRY(Point, 4326) NOT NULL
);

-- ----------------------------------------------------------------------------
-- 4. STAKEHOLDER_USER (KVKK-Compliant Pseudonymized System Actors)
-- ----------------------------------------------------------------------------
CREATE TABLE stakeholder_user (
    user_id                 INTEGER PRIMARY KEY,
    user_code               VARCHAR(32) UNIQUE NOT NULL,
    role                    VARCHAR(30) NOT NULL CHECK (
        role IN ('CITIZEN', 'FIELD_SURVEYOR', 'URBAN_PLANNER', 'MAINTENANCE_TECH')
    ),
    affiliation_unit        VARCHAR(100) NOT NULL,
    home_neighborhood_id    INTEGER NOT NULL REFERENCES neighborhood(neighborhood_id) ON DELETE RESTRICT,
    registered_at           TIMESTAMP NOT NULL,
    is_active               BOOLEAN NOT NULL DEFAULT TRUE
);

-- ----------------------------------------------------------------------------
-- 5. ACCESSIBILITY_AUDIT (GNSS Field Accessibility Inspections — TS 9111)
-- ----------------------------------------------------------------------------
CREATE TABLE accessibility_audit (
    audit_id                    INTEGER PRIMARY KEY,
    green_space_id              INTEGER NOT NULL REFERENCES green_space(green_space_id) ON DELETE CASCADE,
    surveyor_id                 INTEGER NOT NULL REFERENCES stakeholder_user(user_id) ON DELETE RESTRICT,
    audit_date                  DATE NOT NULL,
    wheelchair_ramp_ok          BOOLEAN NOT NULL,
    pathway_slope_pct           NUMERIC(4,1) NOT NULL CHECK (pathway_slope_pct BETWEEN 0 AND 30),
    lighting_score              INTEGER NOT NULL CHECK (lighting_score BETWEEN 1 AND 5),
    safety_score                INTEGER NOT NULL CHECK (safety_score BETWEEN 1 AND 5),
    overall_accessibility_score NUMERIC(5,2) NOT NULL CHECK (overall_accessibility_score BETWEEN 0 AND 100),
    gnss_accuracy_m             NUMERIC(4,2) NOT NULL CHECK (gnss_accuracy_m > 0),
    compliance_status           VARCHAR(20) NOT NULL CHECK (
        compliance_status IN ('COMPLIANT', 'PARTIAL', 'NON_COMPLIANT')
    )
);

-- ----------------------------------------------------------------------------
-- 6. CITIZEN_REPORT (Geotagged Accessibility & Maintenance Incident Reports)
-- ----------------------------------------------------------------------------
CREATE TABLE citizen_report (
    report_id           INTEGER PRIMARY KEY,
    green_space_id      INTEGER NOT NULL REFERENCES green_space(green_space_id) ON DELETE CASCADE,
    reporter_id         INTEGER NOT NULL REFERENCES stakeholder_user(user_id) ON DELETE RESTRICT,
    issue_category      VARCHAR(40) NOT NULL CHECK (
        issue_category IN (
            'BLOCKED_RAMP', 'BROKEN_LIGHTING', 'DAMAGED_PLAYGROUND',
            'SURFACE_HAZARD', 'SAFETY_CONCERN', 'SANITATION'
        )
    ),
    severity_level      VARCHAR(15) NOT NULL CHECK (
        severity_level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')
    ),
    status              VARCHAR(20) NOT NULL CHECK (
        status IN ('SUBMITTED', 'VERIFIED', 'IN_PROGRESS', 'RESOLVED', 'REJECTED')
    ),
    reported_at         TIMESTAMP NOT NULL,
    report_lat          DOUBLE PRECISION NOT NULL,
    report_lon          DOUBLE PRECISION NOT NULL,
    geom                GEOMETRY(Point, 4326) NOT NULL,
    description         TEXT NOT NULL
);

-- ----------------------------------------------------------------------------
-- 7. MAINTENANCE_ACTION (Municipal Work Orders Closing the Feedback Loop)
-- ----------------------------------------------------------------------------
CREATE TABLE maintenance_action (
    action_id           INTEGER PRIMARY KEY,
    green_space_id      INTEGER NOT NULL REFERENCES green_space(green_space_id) ON DELETE CASCADE,
    report_id           INTEGER REFERENCES citizen_report(report_id) ON DELETE SET NULL,
    audit_id            INTEGER REFERENCES accessibility_audit(audit_id) ON DELETE SET NULL,
    technician_id       INTEGER NOT NULL REFERENCES stakeholder_user(user_id) ON DELETE RESTRICT,
    action_type         VARCHAR(50) NOT NULL CHECK (
        action_type IN (
            'RAMP_INSTALLATION', 'LIGHTING_REPAIR', 'PLAYGROUND_FIX',
            'PATHWAY_RESURFACING', 'CANOPY_CARE', 'SECURITY_UPGRADE'
        )
    ),
    work_status         VARCHAR(20) NOT NULL CHECK (
        work_status IN ('SCHEDULED', 'IN_PROGRESS', 'COMPLETED', 'VERIFIED')
    ),
    started_at          TIMESTAMP NOT NULL,
    completed_at        TIMESTAMP,
    cost_try            NUMERIC(10,2) NOT NULL CHECK (cost_try >= 0)
);

-- ----------------------------------------------------------------------------
-- SPATIAL (GIST) & ATTRIBUTE (B-TREE) INDEXES
-- ----------------------------------------------------------------------------
CREATE INDEX idx_neighborhood_geom        ON neighborhood USING GIST (geom);
CREATE INDEX idx_green_space_geom         ON green_space USING GIST (geom);
CREATE INDEX idx_transit_stop_geom        ON transit_stop USING GIST (geom);
CREATE INDEX idx_citizen_report_geom      ON citizen_report USING GIST (geom);

CREATE INDEX idx_neighborhood_district    ON neighborhood (district_name);
CREATE INDEX idx_green_space_nhood        ON green_space (neighborhood_id);
CREATE INDEX idx_transit_stop_nhood       ON transit_stop (neighborhood_id);
CREATE INDEX idx_audit_green_space        ON accessibility_audit (green_space_id);
CREATE INDEX idx_report_green_space       ON citizen_report (green_space_id);
CREATE INDEX idx_report_status            ON citizen_report (status);
CREATE INDEX idx_maint_green_space        ON maintenance_action (green_space_id);
