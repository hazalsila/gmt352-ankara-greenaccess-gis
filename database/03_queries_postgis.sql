-- ============================================================================
-- GMT 352 Geographical Information Systems — Final Project
-- Project: Ankara GreenAccess GIS
-- File: 03_queries_postgis.sql
-- Purpose: 7 Spatial & Analytical SQL Queries supporting Use Cases (UC-01..UC-06)
--          and UN SDG Indicators 11.7.1 & 11.2.1
-- ============================================================================

-- ----------------------------------------------------------------------------
-- QUERY 1 (UC-06 / UN SDG 11.7.1):
-- District-Level Open Public Green Space Share, Per-Capita Green Space,
-- and Inclusive Accessibility Ratio across Metropolitan Ankara
-- (Pre-aggregates green spaces per neighborhood to prevent population fan-out)
-- ----------------------------------------------------------------------------
WITH nhood_gs AS (
    SELECT
        neighborhood_id,
        COUNT(*) FILTER (WHERE is_public_free) AS free_parks,
        COALESCE(SUM(area_m2) FILTER (WHERE is_public_free), 0.0) AS free_green_m2,
        COUNT(*) FILTER (WHERE is_public_free AND wheelchair_accessible) AS wc_parks
    FROM green_space
    GROUP BY neighborhood_id
)
SELECT
    n.district_name,
    COUNT(n.neighborhood_id) AS neighborhood_count,
    SUM(n.population) AS total_population,
    ROUND((SUM(n.built_up_area_m2) / 1000000.0)::numeric, 2) AS built_up_km2,
    COALESCE(SUM(g.free_parks), 0) AS free_public_parks,
    ROUND(COALESCE(SUM(g.free_green_m2), 0)::numeric, 1) AS total_green_m2,
    ROUND(
        (COALESCE(SUM(g.free_green_m2), 0) / NULLIF(SUM(n.built_up_area_m2), 0) * 100.0)::numeric,
        2
    ) AS sdg_11_7_1_green_share_pct,
    ROUND(
        (COALESCE(SUM(g.free_green_m2), 0) / NULLIF(SUM(n.population), 0))::numeric,
        2
    ) AS green_m2_per_capita,
    ROUND(
        (COALESCE(SUM(g.wc_parks), 0)::numeric / NULLIF(COALESCE(SUM(g.free_parks), 0), 0) * 100.0),
        1
    ) AS wheelchair_accessible_park_pct
FROM neighborhood n
LEFT JOIN nhood_gs g ON g.neighborhood_id = n.neighborhood_id
GROUP BY n.district_name
ORDER BY green_m2_per_capita ASC;


-- ----------------------------------------------------------------------------
-- QUERY 2 (UC-06 / Spatial Equity & Vulnerability):
-- Detect Top 15 High-Vulnerability "Green Space Desert" Neighborhoods
-- (High elderly + disabled share combined with critically low green space/capita)
-- ----------------------------------------------------------------------------
WITH nhood_green AS (
    SELECT
        n.neighborhood_id,
        n.name AS neighborhood_name,
        n.district_name,
        n.population,
        n.elderly_pct,
        n.disabled_pct,
        ROUND((n.elderly_pct + n.disabled_pct)::numeric, 2) AS vulnerability_pct,
        COUNT(g.green_space_id) FILTER (WHERE g.is_public_free) AS park_count,
        COALESCE(SUM(g.area_m2) FILTER (WHERE g.is_public_free), 0) AS green_area_m2,
        ROUND((COALESCE(SUM(g.area_m2) FILTER (WHERE g.is_public_free), 0) / n.population)::numeric, 2) AS green_m2_per_capita
    FROM neighborhood n
    LEFT JOIN green_space g ON g.neighborhood_id = n.neighborhood_id
    GROUP BY n.neighborhood_id
)
SELECT
    neighborhood_name,
    district_name,
    population,
    vulnerability_pct,
    park_count,
    green_m2_per_capita,
    ROUND((vulnerability_pct * (10.0 - LEAST(green_m2_per_capita, 10.0)))::numeric, 2) AS equity_priority_index
FROM nhood_green
WHERE green_m2_per_capita < 5.0
ORDER BY equity_priority_index DESC
LIMIT 15;


-- ----------------------------------------------------------------------------
-- QUERY 3 (UC-01 & UC-06 / UN SDG 11.2.1 Multi-Modal Spatial Join):
-- Spatial Proximity Analysis: Transit Stops within 500 m of Major Ankara Parks
-- Uses PostGIS geography ST_DWithin for exact ellipsoidal meters
-- ----------------------------------------------------------------------------
SELECT
    g.green_space_id,
    g.name AS park_name,
    n.district_name,
    g.green_category,
    ROUND(g.area_m2::numeric, 1) AS area_m2,
    COUNT(t.transit_stop_id) AS transit_stops_within_500m,
    COUNT(t.transit_stop_id) FILTER (WHERE t.wheelchair_boarding) AS accessible_stops_within_500m,
    ROUND(MIN(ST_Distance(g.geom::geography, t.geom::geography))::numeric, 1) AS nearest_stop_m,
    CASE
        WHEN COUNT(t.transit_stop_id) = 0 THEN 'TRANSIT_ISOLATED'
        WHEN COUNT(t.transit_stop_id) FILTER (WHERE t.wheelchair_boarding) >= 2 THEN 'HIGH_INCLUSIVE_TRANSIT'
        ELSE 'MODERATE_TRANSIT'
    END AS multimodal_access_tier
FROM green_space g
JOIN neighborhood n ON n.neighborhood_id = g.neighborhood_id
LEFT JOIN transit_stop t
       ON ST_DWithin(g.geom::geography, t.geom::geography, 500)
WHERE g.is_public_free = TRUE
  AND g.area_m2 >= 5000
GROUP BY g.green_space_id, g.name, n.district_name, g.green_category, g.area_m2
ORDER BY transit_stops_within_500m DESC, area_m2 DESC
LIMIT 20;


-- ----------------------------------------------------------------------------
-- QUERY 4 (UC-03 / Scopus Paper Operationalization — Cimini et al., 2024):
-- VGI (OSM) Accessibility Tag Accuracy vs. GNSS Field Accessibility Audits
-- Quantifies false positives where OSM tags overstate real-world compliance
-- ----------------------------------------------------------------------------
SELECT
    n.district_name,
    COUNT(a.audit_id) AS audited_parks,
    COUNT(a.audit_id) FILTER (WHERE a.compliance_status = 'COMPLIANT') AS compliant_count,
    COUNT(a.audit_id) FILTER (WHERE a.compliance_status = 'NON_COMPLIANT') AS non_compliant_count,
    COUNT(a.audit_id) FILTER (
        WHERE g.wheelchair_accessible = TRUE AND a.wheelchair_ramp_ok = FALSE
    ) AS osm_false_positive_ramps,
    ROUND(AVG(a.overall_accessibility_score)::numeric, 2) AS avg_accessibility_score,
    ROUND(AVG(a.pathway_slope_pct)::numeric, 2) AS avg_pathway_slope_pct,
    ROUND(AVG(a.gnss_accuracy_m)::numeric, 2) AS avg_gnss_accuracy_m
FROM accessibility_audit a
JOIN green_space g ON g.green_space_id = a.green_space_id
JOIN neighborhood n ON n.neighborhood_id = g.neighborhood_id
GROUP BY n.district_name
ORDER BY avg_accessibility_score DESC;


-- ----------------------------------------------------------------------------
-- QUERY 5 (UC-01 / Citizen Inclusive Park Finder):
-- Find Verified TS 9111 Compliant, Well-Lit, High-Canopy Parks
-- with Wheelchair-Accessible Public Transit within 500 m
-- ----------------------------------------------------------------------------
SELECT
    g.name AS park_name,
    n.name AS neighborhood_name,
    n.district_name,
    g.green_category,
    ROUND(g.area_m2::numeric, 0) AS area_m2,
    g.canopy_cover_pct,
    a.overall_accessibility_score,
    a.lighting_score,
    a.safety_score,
    COUNT(t.transit_stop_id) AS accessible_transit_stops_500m
FROM green_space g
JOIN neighborhood n ON n.neighborhood_id = g.neighborhood_id
JOIN accessibility_audit a ON a.green_space_id = g.green_space_id
JOIN transit_stop t
  ON ST_DWithin(g.geom::geography, t.geom::geography, 500)
 AND t.wheelchair_boarding = TRUE
WHERE g.is_public_free = TRUE
  AND a.compliance_status = 'COMPLIANT'
  AND a.lighting_score >= 4
GROUP BY g.green_space_id, g.name, n.name, n.district_name, g.green_category,
         g.area_m2, g.canopy_cover_pct, a.overall_accessibility_score,
         a.lighting_score, a.safety_score
ORDER BY a.overall_accessibility_score DESC, accessible_transit_stops_500m DESC
LIMIT 15;


-- ----------------------------------------------------------------------------
-- QUERY 6 (UC-02 & UC-04 / Citizen Incident Hotspot & Dispatch Queue):
-- Active HIGH/CRITICAL Geotagged Citizen Reports Awaiting Resolution
-- ----------------------------------------------------------------------------
SELECT
    r.report_id,
    g.name AS park_name,
    n.district_name,
    r.issue_category,
    r.severity_level,
    r.status AS report_status,
    u.user_code AS reporter_code,
    r.reported_at,
    COALESCE(m.work_status, 'UNASSIGNED') AS maintenance_status
FROM citizen_report r
JOIN green_space g ON g.green_space_id = r.green_space_id
JOIN neighborhood n ON n.neighborhood_id = g.neighborhood_id
JOIN stakeholder_user u ON u.user_id = r.reporter_id
LEFT JOIN maintenance_action m ON m.report_id = r.report_id
WHERE r.severity_level IN ('HIGH', 'CRITICAL')
  AND r.status IN ('SUBMITTED', 'VERIFIED', 'IN_PROGRESS')
ORDER BY
    CASE r.severity_level WHEN 'CRITICAL' THEN 1 ELSE 2 END,
    r.reported_at ASC
LIMIT 20;


-- ----------------------------------------------------------------------------
-- QUERY 7 (UC-05 & Municipal Policy / Maintenance Equity & Budget Efficiency):
-- Maintenance Expenditure, Resolution Duration & Proactive vs. Reactive Split
-- ----------------------------------------------------------------------------
SELECT
    m.action_type,
    COUNT(m.action_id) AS total_actions,
    COUNT(m.action_id) FILTER (WHERE m.report_id IS NOT NULL) AS citizen_triggered,
    COUNT(m.action_id) FILTER (WHERE m.audit_id IS NOT NULL) AS audit_triggered,
    COUNT(m.action_id) FILTER (WHERE m.work_status IN ('COMPLETED', 'VERIFIED')) AS completed_actions,
    ROUND(SUM(m.cost_try)::numeric, 2) AS total_cost_try,
    ROUND(AVG(m.cost_try)::numeric, 2) AS avg_cost_try,
    ROUND(
        AVG(EXTRACT(EPOCH FROM (m.completed_at - m.started_at)) / 86400.0)
        FILTER (WHERE m.completed_at IS NOT NULL)::numeric,
        1
    ) AS avg_resolution_days
FROM maintenance_action m
GROUP BY m.action_type
ORDER BY total_cost_try DESC;
