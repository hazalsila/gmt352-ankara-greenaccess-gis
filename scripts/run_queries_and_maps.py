"""
Execute all 7 spatial & analytical SQL queries against database/ankara_greenaccess.db,
export CSV result tables to outputs/queries/, and generate publication-quality
GIS maps & SDG 11.7.1 / 11.2.1 insight visualizations in outputs/maps/.
"""

import math
import os
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "ankara_greenaccess.db")
Q_OUT = os.path.join(BASE_DIR, "outputs", "queries")
M_OUT = os.path.join(BASE_DIR, "outputs", "maps")
os.makedirs(Q_OUT, exist_ok=True)
os.makedirs(M_OUT, exist_ok=True)


def haversine_m(lat1, lon1, lat2, lon2):
    if None in (lat1, lon1, lat2, lon2):
        return None
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def connect_spatial_sqlite():
    conn = sqlite3.connect(DB_PATH)
    # Register exact ellipsoidal/spherical Haversine distance (meters) matching PostGIS geography ST_Distance
    conn.create_function("st_distance_m", 4, haversine_m)
    return conn


QUERIES = [
    (
        "q1_sdg1171_district_summary",
        "Query 1 (UC-06 / UN SDG 11.7.1): District-Level Open Public Green Space Share & Per-Capita Metrics",
        """
        SELECT
            n.district_name,
            COUNT(DISTINCT n.neighborhood_id) AS neighborhood_count,
            SUM(n.population) AS total_population,
            ROUND(SUM(n.built_up_area_m2) / 1000000.0, 2) AS built_up_km2,
            COUNT(CASE WHEN g.is_public_free = 1 THEN g.green_space_id END) AS free_public_parks,
            ROUND(COALESCE(SUM(CASE WHEN g.is_public_free = 1 THEN g.area_m2 ELSE 0 END), 0), 1) AS total_green_m2,
            ROUND(
                COALESCE(SUM(CASE WHEN g.is_public_free = 1 THEN g.area_m2 ELSE 0 END), 0)
                / NULLIF(SUM(n.built_up_area_m2), 0) * 100.0, 2
            ) AS sdg_11_7_1_green_share_pct,
            ROUND(
                COALESCE(SUM(CASE WHEN g.is_public_free = 1 THEN g.area_m2 ELSE 0 END), 0)
                / NULLIF(SUM(n.population), 0), 2
            ) AS green_m2_per_capita,
            ROUND(
                100.0 * SUM(CASE WHEN g.is_public_free = 1 AND g.wheelchair_accessible = 1 THEN 1 ELSE 0 END)
                / NULLIF(SUM(CASE WHEN g.is_public_free = 1 THEN 1 ELSE 0 END), 0), 1
            ) AS wheelchair_accessible_park_pct
        FROM neighborhood n
        LEFT JOIN (
            SELECT neighborhood_id,
                   COUNT(CASE WHEN is_public_free = 1 THEN 1 END) AS free_cnt,
                   SUM(CASE WHEN is_public_free = 1 THEN area_m2 ELSE 0 END) AS free_area,
                   SUM(CASE WHEN is_public_free = 1 AND wheelchair_accessible = 1 THEN 1 ELSE 0 END) AS wc_cnt
            FROM green_space
            GROUP BY neighborhood_id
        ) gs ON gs.neighborhood_id = n.neighborhood_id
        LEFT JOIN green_space g ON 1 = 0
        GROUP BY n.district_name
        """
    ),
]

# Notice: Using clean pre-aggregated CTE avoids fan-out multiplying neighborhood population!
# Let's define all 7 clean, mathematically exact SQL queries below.
EXACT_QUERIES = [
    (
        "q1_sdg1171_district_summary",
        "Query 1 (UC-06 / UN SDG 11.7.1): District-Level Open Public Green Space Share & Per-Capita Metrics",
        """
        WITH nhood_gs AS (
            SELECT
                neighborhood_id,
                COUNT(CASE WHEN is_public_free = 1 THEN 1 END) AS free_parks,
                COALESCE(SUM(CASE WHEN is_public_free = 1 THEN area_m2 ELSE 0 END), 0.0) AS free_green_m2,
                SUM(CASE WHEN is_public_free = 1 AND wheelchair_accessible = 1 THEN 1 ELSE 0 END) AS wc_parks
            FROM green_space
            GROUP BY neighborhood_id
        )
        SELECT
            n.district_name,
            COUNT(n.neighborhood_id) AS neighborhood_count,
            SUM(n.population) AS total_population,
            ROUND(SUM(n.built_up_area_m2) / 1000000.0, 2) AS built_up_km2,
            COALESCE(SUM(g.free_parks), 0) AS free_public_parks,
            ROUND(COALESCE(SUM(g.free_green_m2), 0.0), 1) AS total_green_m2,
            ROUND(COALESCE(SUM(g.free_green_m2), 0.0) / SUM(n.built_up_area_m2) * 100.0, 2) AS sdg_11_7_1_green_share_pct,
            ROUND(COALESCE(SUM(g.free_green_m2), 0.0) / SUM(n.population), 2) AS green_m2_per_capita,
            ROUND(100.0 * COALESCE(SUM(g.wc_parks), 0) / NULLIF(COALESCE(SUM(g.free_parks), 0), 0), 1) AS wheelchair_accessible_park_pct
        FROM neighborhood n
        LEFT JOIN nhood_gs g ON g.neighborhood_id = n.neighborhood_id
        GROUP BY n.district_name
        ORDER BY green_m2_per_capita ASC;
        """
    ),
    (
        "q2_green_space_deserts",
        "Query 2 (UC-06 / Spatial Equity): Top 15 High-Vulnerability 'Green Space Desert' Neighborhoods",
        """
        WITH nhood_green AS (
            SELECT
                n.neighborhood_id,
                n.name AS neighborhood_name,
                n.district_name,
                n.population,
                n.elderly_pct,
                n.disabled_pct,
                ROUND(n.elderly_pct + n.disabled_pct, 2) AS vulnerability_pct,
                COUNT(CASE WHEN g.is_public_free = 1 THEN g.green_space_id END) AS park_count,
                COALESCE(SUM(CASE WHEN g.is_public_free = 1 THEN g.area_m2 ELSE 0 END), 0.0) AS green_area_m2,
                ROUND(COALESCE(SUM(CASE WHEN g.is_public_free = 1 THEN g.area_m2 ELSE 0 END), 0.0) / n.population, 2) AS green_m2_per_capita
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
            ROUND(vulnerability_pct * (10.0 - MIN(green_m2_per_capita, 10.0)), 2) AS equity_priority_index
        FROM nhood_green
        WHERE green_m2_per_capita < 5.0
        ORDER BY equity_priority_index DESC
        LIMIT 15;
        """
    ),
    (
        "q3_multimodal_transit_500m",
        "Query 3 (UC-01 & SDG 11.2.1): Multi-Modal Spatial Proximity — Transit Stops within 500 m of Major Parks",
        """
        SELECT
            g.green_space_id,
            g.name AS park_name,
            n.district_name,
            g.green_category,
            ROUND(g.area_m2, 1) AS area_m2,
            COUNT(t.transit_stop_id) AS transit_stops_within_500m,
            SUM(CASE WHEN t.wheelchair_boarding = 1 THEN 1 ELSE 0 END) AS accessible_stops_within_500m,
            ROUND(MIN(st_distance_m(g.latitude, g.longitude, t.latitude, t.longitude)), 1) AS nearest_stop_m,
            CASE
                WHEN COUNT(t.transit_stop_id) = 0 THEN 'TRANSIT_ISOLATED'
                WHEN SUM(CASE WHEN t.wheelchair_boarding = 1 THEN 1 ELSE 0 END) >= 2 THEN 'HIGH_INCLUSIVE_TRANSIT'
                ELSE 'MODERATE_TRANSIT'
            END AS multimodal_access_tier
        FROM green_space g
        JOIN neighborhood n ON n.neighborhood_id = g.neighborhood_id
        LEFT JOIN transit_stop t
               ON ABS(g.latitude - t.latitude) <= 0.0055
              AND ABS(g.longitude - t.longitude) <= 0.0070
              AND st_distance_m(g.latitude, g.longitude, t.latitude, t.longitude) <= 500.0
        WHERE g.is_public_free = 1
          AND g.area_m2 >= 5000.0
        GROUP BY g.green_space_id, g.name, n.district_name, g.green_category, g.area_m2
        ORDER BY transit_stops_within_500m DESC, area_m2 DESC
        LIMIT 20;
        """
    ),
    (
        "q4_vgi_vs_field_audit_gap",
        "Query 4 (UC-03 / Cimini et al. 2024): VGI (OSM) Tag Accuracy vs. GNSS Field Accessibility Audits",
        """
        SELECT
            n.district_name,
            COUNT(a.audit_id) AS audited_parks,
            SUM(CASE WHEN a.compliance_status = 'COMPLIANT' THEN 1 ELSE 0 END) AS compliant_count,
            SUM(CASE WHEN a.compliance_status = 'NON_COMPLIANT' THEN 1 ELSE 0 END) AS non_compliant_count,
            SUM(CASE WHEN g.wheelchair_accessible = 1 AND a.wheelchair_ramp_ok = 0 THEN 1 ELSE 0 END) AS osm_false_positive_ramps,
            ROUND(AVG(a.overall_accessibility_score), 2) AS avg_accessibility_score,
            ROUND(AVG(a.pathway_slope_pct), 2) AS avg_pathway_slope_pct,
            ROUND(AVG(a.gnss_accuracy_m), 2) AS avg_gnss_accuracy_m
        FROM accessibility_audit a
        JOIN green_space g ON g.green_space_id = a.green_space_id
        JOIN neighborhood n ON n.neighborhood_id = g.neighborhood_id
        GROUP BY n.district_name
        ORDER BY avg_accessibility_score DESC;
        """
    ),
    (
        "q5_citizen_inclusive_park_finder",
        "Query 5 (UC-01): Citizen Finder — Verified TS 9111 Compliant, Well-Lit Parks with Accessible Transit <= 500 m",
        """
        SELECT
            g.name AS park_name,
            n.name AS neighborhood_name,
            n.district_name,
            g.green_category,
            ROUND(g.area_m2, 0) AS area_m2,
            g.canopy_cover_pct,
            a.overall_accessibility_score,
            a.lighting_score,
            a.safety_score,
            COUNT(t.transit_stop_id) AS accessible_transit_stops_500m
        FROM green_space g
        JOIN neighborhood n ON n.neighborhood_id = g.neighborhood_id
        JOIN accessibility_audit a ON a.green_space_id = g.green_space_id
        JOIN transit_stop t
          ON ABS(g.latitude - t.latitude) <= 0.0055
         AND ABS(g.longitude - t.longitude) <= 0.0070
         AND st_distance_m(g.latitude, g.longitude, t.latitude, t.longitude) <= 500.0
         AND t.wheelchair_boarding = 1
        WHERE g.is_public_free = 1
          AND a.compliance_status = 'COMPLIANT'
          AND a.lighting_score >= 4
        GROUP BY g.green_space_id, g.name, n.name, n.district_name, g.green_category,
                 g.area_m2, g.canopy_cover_pct, a.overall_accessibility_score,
                 a.lighting_score, a.safety_score
        ORDER BY a.overall_accessibility_score DESC, accessible_transit_stops_500m DESC
        LIMIT 15;
        """
    ),
    (
        "q6_active_critical_reports",
        "Query 6 (UC-02 & UC-04): Active HIGH/CRITICAL Geotagged Citizen Accessibility Reports Awaiting Resolution",
        """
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
        """
    ),
    (
        "q7_maintenance_cost_efficiency",
        "Query 7 (UC-05 & Policy): Maintenance Expenditure, Resolution Duration & Proactive vs. Reactive Split",
        """
        SELECT
            m.action_type,
            COUNT(m.action_id) AS total_actions,
            SUM(CASE WHEN m.report_id IS NOT NULL THEN 1 ELSE 0 END) AS citizen_triggered,
            SUM(CASE WHEN m.audit_id IS NOT NULL THEN 1 ELSE 0 END) AS audit_triggered,
            SUM(CASE WHEN m.work_status IN ('COMPLETED', 'VERIFIED') THEN 1 ELSE 0 END) AS completed_actions,
            ROUND(SUM(m.cost_try), 2) AS total_cost_try,
            ROUND(AVG(m.cost_try), 2) AS avg_cost_try,
            ROUND(
                AVG(CASE WHEN m.completed_at IS NOT NULL
                    THEN (julianday(m.completed_at) - julianday(m.started_at)) END), 1
            ) AS avg_resolution_days
        FROM maintenance_action m
        GROUP BY m.action_type
        ORDER BY total_cost_try DESC;
        """
    ),
]


def generate_maps_and_charts(conn, results):
    # ------------------------------------------------------------------
    # MAP 1: Spatial Distribution Map of Ankara Green Spaces, Transit Stops & Active Critical Reports
    # ------------------------------------------------------------------
    nhoods = pd.read_sql_query("SELECT * FROM neighborhood", conn)
    greens = pd.read_sql_query(
        """
        SELECT g.*, a.compliance_status, a.overall_accessibility_score
        FROM green_space g
        LEFT JOIN accessibility_audit a ON a.green_space_id = g.green_space_id
        """,
        conn,
    )
    transits = pd.read_sql_query("SELECT * FROM transit_stop", conn)
    crit_reports = pd.read_sql_query(
        "SELECT * FROM citizen_report WHERE severity_level IN ('HIGH','CRITICAL') AND status != 'RESOLVED'",
        conn,
    )

    fig, ax = plt.subplots(figsize=(13.5, 10.5))
    ax.set_facecolor("#F4F7FA")
    ax.grid(True, linestyle="--", alpha=0.45, color="#94A3B8", zorder=0)

    # Transit stops (subtle background layer)
    ax.scatter(transits["longitude"], transits["latitude"],
               s=10, c="#64748B", alpha=0.35, label=f"OSM Transit Stops (n={len(transits)})", zorder=1)

    # Green spaces colored by audit compliance status
    status_styles = [
        ("COMPLIANT",     "#15803D", "Audited: COMPLIANT (TS 9111)"),
        ("PARTIAL",       "#D97706", "Audited: PARTIAL Compliance"),
        ("NON_COMPLIANT", "#DC2626", "Audited: NON-COMPLIANT"),
        (None,            "#6EE7B7", "Unverified OSM Green Space"),
    ]
    for st, col, lbl in status_styles:
        if st is None:
            sub = greens[greens["compliance_status"].isna()]
        else:
            sub = greens[greens["compliance_status"] == st]
        sizes = np.clip(np.sqrt(sub["area_m2"]) * 0.42, 18, 175)
        ax.scatter(sub["longitude"], sub["latitude"], s=sizes, c=col,
                   edgecolors="#1E293B", linewidths=0.45, alpha=0.86, label=f"{lbl} (n={len(sub)})", zorder=3)

    # Active high/critical citizen reports
    ax.scatter(crit_reports["report_lon"], crit_reports["report_lat"],
               s=46, marker="^", c="#7C2D12", edgecolors="white", linewidths=0.6,
               label=f"Active High/Critical Reports (n={len(crit_reports)})", zorder=4)

    # District centroid labels
    dist_centers = nhoods.groupby("district_name")[["centroid_lon", "centroid_lat"]].mean().reset_index()
    for _, row in dist_centers.iterrows():
        ax.text(row["centroid_lon"], row["centroid_lat"], row["district_name"].upper(),
                fontsize=9.2, fontweight="bold", color="#0F172A", ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#334155", alpha=0.84, lw=0.8))

    ax.set_title("Ankara GreenAccess GIS — Spatial Distribution of Real OSM Green Spaces,\nAccessibility Compliance & Public Transit Integration (EPSG:4326)",
                 fontsize=13.5, fontweight="bold", color="#133C55", pad=14)
    ax.set_xlabel("Longitude (°E — WGS84 / EPSG:4326)", fontsize=10.5, fontweight="bold", color="#1E293B")
    ax.set_ylabel("Latitude (°N — WGS84 / EPSG:4326)", fontsize=10.5, fontweight="bold", color="#1E293B")
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.8)

    # North arrow & attribution
    ax.annotate("N", xy=(0.04, 0.94), xytext=(0.04, 0.87), xycoords="axes fraction",
                ha="center", va="center", fontsize=12, fontweight="bold", color="#133C55",
                arrowprops=dict(arrowstyle="-|>", color="#133C55", lw=2.0))
    ax.text(0.01, 0.015, "Data Source: © OpenStreetMap contributors (ODbL 1.0) + Simulated GNSS Audits & Citizen Reports | GMT 352 Hacettepe Geomatics",
            transform=ax.transAxes, fontsize=7.8, color="#475569")

    p1 = os.path.join(M_OUT, "map1_ankara_greenaccess_overview.png")
    fig.savefig(p1, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Generated map -> {p1}")

    # ------------------------------------------------------------------
    # CHART 2: UN SDG 11.7.1 Per-Capita Green Space & Inclusive Accessibility by District
    # ------------------------------------------------------------------
    q1 = results["q1_sdg1171_district_summary"].sort_values("green_m2_per_capita", ascending=True)
    q4 = results["q4_vgi_vs_field_audit_gap"].set_index("district_name")
    q1_merged = q1.join(q4[["avg_accessibility_score", "osm_false_positive_ramps"]], on="district_name")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.4))
    y_pos = np.arange(len(q1_merged))
    colors1 = ["#DC2626" if v < 9.0 else "#15803D" for v in q1_merged["green_m2_per_capita"]]

    bars1 = ax1.barh(y_pos, q1_merged["green_m2_per_capita"], color=colors1, alpha=0.88, edgecolor="#1E293B", lw=0.7)
    ax1.axvline(9.0, color="#D97706", linestyle="--", lw=1.6, label="WHO Minimum (9 m²/person)")
    ax1.axvline(10.0, color="#1D4E89", linestyle="-.", lw=1.6, label="Turkish Spatial Plans Reg. (10 m²/person)")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(q1_merged["district_name"], fontsize=10, fontweight="bold")
    ax1.set_xlabel("Public Green Space per Capita (m² / person)", fontsize=10, fontweight="bold")
    ax1.set_title("UN SDG 11.7.1 — Per-Capita Free Public Green Space\nAcross Ankara Metropolitan Districts",
                  fontsize=11.5, fontweight="bold", color="#133C55")
    ax1.grid(axis="x", linestyle="--", alpha=0.45)
    ax1.legend(loc="lower right", fontsize=8.5)
    for bar, val in zip(bars1, q1_merged["green_m2_per_capita"]):
        ax1.text(val + 0.15, bar.get_y() + bar.get_height() / 2, f"{val:.2f} m²",
                 va="center", fontsize=8.8, fontweight="bold", color="#1E293B")

    # Right panel: Avg GNSS Accessibility Audit Score vs Wheelchair Accessible Share
    x = np.arange(len(q1_merged))
    w = 0.38
    ax2.barh(x - w / 2, q1_merged["avg_accessibility_score"], height=w, color="#2A6F97",
             label="Mean GNSS Audit Score (0–100)")
    ax2.barh(x + w / 2, q1_merged["wheelchair_accessible_park_pct"], height=w, color="#2E7D5B",
             label="OSM Wheelchair-Accessible Parks (%)")
    ax2.axvline(75.0, color="#15803D", linestyle=":", lw=1.5, label="TS 9111 Compliance Threshold (75)")
    ax2.set_yticks(x)
    ax2.set_yticklabels(q1_merged["district_name"], fontsize=10, fontweight="bold")
    ax2.set_xlabel("Score (0–100) / Share (%)", fontsize=10, fontweight="bold")
    ax2.set_title("Inclusive Accessibility Audit Scores vs. OSM Tags\n(Operationalizing Cimini et al., 2024)",
                  fontsize=11.5, fontweight="bold", color="#133C55")
    ax2.set_xlim(0, 108)
    ax2.grid(axis="x", linestyle="--", alpha=0.45)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=8.3, frameon=True)

    fig.tight_layout(pad=2.0)
    p2 = os.path.join(M_OUT, "chart2_sdg1171_district_equity.png")
    fig.savefig(p2, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Generated chart -> {p2}")

    # ------------------------------------------------------------------
    # CHART 3: Maintenance Expenditure & Proactive (Audit) vs Reactive (Citizen) Actions
    # ------------------------------------------------------------------
    q7 = results["q7_maintenance_cost_efficiency"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 5.8))

    labels = [t.replace("_", "\n") for t in q7["action_type"]]
    x = np.arange(len(q7))
    ax1.bar(x, q7["citizen_triggered"], label="Reactive (Citizen Report Triggered)", color="#D97706", edgecolor="#1E293B", lw=0.6)
    ax1.bar(x, q7["audit_triggered"], bottom=q7["citizen_triggered"], label="Proactive (Field Audit Triggered)", color="#1F6F78", edgecolor="#1E293B", lw=0.6)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=8.8, fontweight="bold")
    ax1.set_ylabel("Number of Work Orders", fontsize=10, fontweight="bold")
    ax1.set_title("Municipal Maintenance Actions by Trigger Source\n(Closed-Loop Citizen + Field Audit Workflow)",
                  fontsize=11.5, fontweight="bold", color="#133C55")
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.legend(fontsize=8.8)

    bars_c = ax2.bar(x, q7["total_cost_try"] / 1000.0, color="#133C55", alpha=0.9, edgecolor="#1E293B", lw=0.6)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=8.8, fontweight="bold")
    ax2.set_ylabel("Total Expenditure (Thousand TRY)", fontsize=10, fontweight="bold")
    ax2.set_title("Total Municipal Expenditure & Mean Resolution Time\nby Maintenance Intervention Type",
                  fontsize=11.5, fontweight="bold", color="#133C55")
    ax2.grid(axis="y", linestyle="--", alpha=0.45)
    for bar, days in zip(bars_c, q7["avg_resolution_days"]):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 45, f"{h:,.0f}k ₺\n({days:.1f}d)",
                 ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#1E293B")
    ax2.set_ylim(0, (q7["total_cost_try"].max() / 1000.0) * 1.24)

    fig.tight_layout(pad=2.0)
    p3 = os.path.join(M_OUT, "chart3_maintenance_budget_efficiency.png")
    fig.savefig(p3, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Generated chart -> {p3}")


def main():
    conn = connect_spatial_sqlite()
    results = {}

    summary_lines = []
    for qkey, qtitle, qsql in EXACT_QUERIES:
        df = pd.read_sql_query(qsql, conn)
        results[qkey] = df
        out_csv = os.path.join(Q_OUT, f"{qkey}.csv")
        df.to_csv(out_csv, index=False, encoding="utf-8-sig")
        print(f"\n=== {qtitle} ===")
        print(f"Rows returned: {len(df)} | Saved -> {out_csv}")
        print(df.head(10).to_string(index=False))
        summary_lines.append((qkey, qtitle, len(df)))

    generate_maps_and_charts(conn, results)
    conn.close()
    print("\nAll 7 queries executed and 3 GIS maps/charts generated successfully.")


if __name__ == "__main__":
    main()
