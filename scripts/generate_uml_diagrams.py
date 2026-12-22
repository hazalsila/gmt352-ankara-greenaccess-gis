"""
Generate publication-quality ER Diagram and 3 UML Design Diagrams
(Class Diagram, Use-Case Diagram, Sequence Diagram) as both 300 DPI PNG
and crisp vector SVG for GMT 352 Final Project — Ankara GreenAccess GIS.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Polygon, FancyArrowPatch, Rectangle, Circle

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG_DIR = os.path.join(BASE_DIR, "diagrams")
os.makedirs(DIAG_DIR, exist_ok=True)

# Clean academic Geomatics color palette
C_NAVY = "#133C55"
C_TEAL = "#1F6F78"
C_GREEN = "#2E7D5B"
C_LIGHT_BLUE = "#EBF4F8"
C_LIGHT_GREEN = "#E9F5EF"
C_LIGHT_AMBER = "#FDF6E7"
C_AMBER_BORDER = "#B7791F"
C_BORDER = "#2B4C65"
C_TEXT = "#1A2530"
C_MUTED = "#526575"
C_BG = "#FFFFFF"


def save_fig(fig, name: str):
    png_path = os.path.join(DIAG_DIR, f"{name}.png")
    svg_path = os.path.join(DIAG_DIR, f"{name}.svg")
    fig.savefig(png_path, dpi=300, bbox_inches="tight", facecolor=C_BG)
    fig.savefig(svg_path, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)
    print(f"Rendered: {png_path} & {svg_path}")


# ---------------------------------------------------------------------------
# 1. ENTITY-RELATIONSHIP DIAGRAM (7 Entities — Crow's Foot / Relational Style)
# ---------------------------------------------------------------------------
def draw_entity_box(ax, x, y, w, h, title, fields, header_color=C_NAVY, body_color="#F8FBFD"):
    # Outer box
    rect = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor=body_color, edgecolor=header_color, linewidth=1.6, zorder=3
    )
    ax.add_patch(rect)
    # Header bar
    hdr_h = 0.48
    hdr = FancyBboxPatch(
        (x, y + h - hdr_h), w, hdr_h,
        boxstyle="round,pad=0.02,rounding_size=0.10",
        facecolor=header_color, edgecolor=header_color, linewidth=1.2, zorder=4
    )
    ax.add_patch(hdr)
    # Square off bottom of header
    ax.add_patch(Rectangle((x - 0.01, y + h - hdr_h - 0.01), w + 0.02, 0.14,
                           facecolor=header_color, edgecolor="none", zorder=4))
    ax.text(x + w / 2, y + h - hdr_h / 2 + 0.02, title, color="white",
            fontsize=10.5, fontweight="bold", ha="center", va="center", zorder=5,
            family="DejaVu Sans")
    # Fields
    row_h = (h - hdr_h - 0.15) / max(len(fields), 1)
    for i, (key_tag, fname, ftype) in enumerate(fields):
        fy = y + h - hdr_h - 0.12 - (i + 0.5) * row_h
        if key_tag == "PK":
            badge_c = "#C53030"
            ax.text(x + 0.12, fy, "PK", color=badge_c, fontsize=7.8, fontweight="bold",
                    ha="left", va="center", zorder=5, family="DejaVu Sans")
        elif key_tag == "FK":
            badge_c = "#2B6CB0"
            ax.text(x + 0.12, fy, "FK", color=badge_c, fontsize=7.8, fontweight="bold",
                    ha="left", va="center", zorder=5, family="DejaVu Sans")
        elif key_tag == "GEOM":
            badge_c = "#2F855A"
            ax.text(x + 0.10, fy, "GIS", color=badge_c, fontsize=7.5, fontweight="bold",
                    ha="left", va="center", zorder=5, family="DejaVu Sans")
        elif key_tag == "UK":
            ax.text(x + 0.12, fy, "UK", color="#975A16", fontsize=7.8, fontweight="bold",
                    ha="left", va="center", zorder=5, family="DejaVu Sans")
        ax.text(x + 0.62, fy, fname, color=C_TEXT, fontsize=8.3,
                fontweight="bold" if key_tag == "PK" else "normal",
                ha="left", va="center", zorder=5, family="DejaVu Sans")
        ax.text(x + w - 0.12, fy, ftype, color=C_MUTED, fontsize=7.5,
                ha="right", va="center", zorder=5, family="DejaVu Sans Mono")


def draw_er_edge(ax, pts, label, card1, card2, label_offset=(0, 0), c1_offset=(0, 0), c2_offset=(0, 0)):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color="#335C75", linewidth=1.5, zorder=2)
    # Place endpoints dots / crow-foot markers
    ax.scatter([xs[0]], [ys[0]], color="#335C75", s=18, zorder=3)
    ax.scatter([xs[-1]], [ys[-1]], color="#335C75", s=24, marker="D", zorder=3)
    # Midpoint label
    mid_idx = len(pts) // 2
    if len(pts) % 2 == 0:
        mx = (pts[mid_idx - 1][0] + pts[mid_idx][0]) / 2 + label_offset[0]
        my = (pts[mid_idx - 1][1] + pts[mid_idx][1]) / 2 + label_offset[1]
    else:
        mx = pts[mid_idx][0] + label_offset[0]
        my = pts[mid_idx][1] + label_offset[1]
    ax.text(mx, my, label, fontsize=8.0, color=C_NAVY, fontweight="bold",
            ha="center", va="center", zorder=6,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="#CBD5E0", lw=0.8))
    # Cardinalities
    ax.text(pts[0][0] + c1_offset[0], pts[0][1] + c1_offset[1], card1,
            fontsize=8.2, fontweight="bold", color="#C53030", ha="center", va="center", zorder=6,
            bbox=dict(boxstyle="round,pad=0.08", facecolor="white", edgecolor="none", alpha=0.85))
    ax.text(pts[-1][0] + c2_offset[0], pts[-1][1] + c2_offset[1], card2,
            fontsize=8.2, fontweight="bold", color="#2B6CB0", ha="center", va="center", zorder=6,
            bbox=dict(boxstyle="round,pad=0.08", facecolor="white", edgecolor="none", alpha=0.85))


def render_er_diagram():
    fig, ax = plt.subplots(figsize=(18.5, 12.6))
    ax.set_xlim(0, 18.5)
    ax.set_ylim(-0.35, 12.25)
    ax.axis("off")

    # Title banner
    ax.text(9.25, 11.88, "Entity–Relationship (ER) Diagram — Ankara GreenAccess GIS",
            fontsize=15.5, fontweight="bold", color=C_NAVY, ha="center", va="center", family="DejaVu Sans")
    ax.text(9.25, 11.48, "7 Normalized Entities (3NF) | PostGIS EPSG:4326 Spatial Schema | UN SDG 11.7.1 & 11.2.1 Monitoring",
            fontsize=9.8, color=C_MUTED, ha="center", va="center", family="DejaVu Sans")

    # Row 1 (Top): NEIGHBORHOOD (left), GREEN_SPACE (center), TRANSIT_STOP (right)
    draw_entity_box(ax, 0.45, 7.1, 4.7, 3.75, "NEIGHBORHOOD", [
        ("PK", "neighborhood_id", "SERIAL"),
        ("", "osm_id", "BIGINT"),
        ("", "name", "VARCHAR(120)"),
        ("", "district_name", "VARCHAR(60)"),
        ("", "population", "INTEGER"),
        ("", "built_up_area_m2", "DOUBLE"),
        ("", "elderly_pct / child_pct", "NUMERIC"),
        ("", "disabled_pct", "NUMERIC(5,2)"),
        ("GEOM", "geom", "Point(4326)"),
    ], header_color=C_NAVY, body_color="#F5FAFC")

    draw_entity_box(ax, 6.6, 6.8, 5.2, 4.05, "GREEN_SPACE", [
        ("PK", "green_space_id", "SERIAL"),
        ("", "osm_id", "BIGINT"),
        ("", "name", "VARCHAR(160)"),
        ("", "green_category", "VARCHAR(40)"),
        ("FK", "neighborhood_id", "INTEGER"),
        ("", "area_m2", "DOUBLE"),
        ("", "is_public_free", "BOOLEAN"),
        ("", "wheelchair_accessible", "BOOLEAN"),
        ("", "has_lighting / canopy_pct", "BOOL/NUM"),
        ("", "data_source", "VARCHAR(40)"),
        ("GEOM", "geom", "Geom(4326)"),
    ], header_color=C_GREEN, body_color=C_LIGHT_GREEN)

    draw_entity_box(ax, 13.3, 7.25, 4.75, 3.6, "TRANSIT_STOP", [
        ("PK", "transit_stop_id", "SERIAL"),
        ("", "osm_id", "BIGINT"),
        ("", "stop_name", "VARCHAR(160)"),
        ("", "transit_type", "VARCHAR(30)"),
        ("FK", "neighborhood_id", "INTEGER"),
        ("", "wheelchair_boarding", "BOOLEAN"),
        ("", "operator_name", "VARCHAR(80)"),
        ("GEOM", "geom", "Point(4326)"),
    ], header_color=C_TEAL, body_color="#F0F9FA")

    # Row 2 (Bottom): generously spaced boxes so labels & cardinalities breathe cleanly
    draw_entity_box(ax, 0.45, 1.35, 3.95, 3.45, "STAKEHOLDER_USER", [
        ("PK", "user_id", "SERIAL"),
        ("UK", "user_code", "VARCHAR(32)"),
        ("", "role", "VARCHAR(30)"),
        ("", "affiliation_unit", "VARCHAR(100)"),
        ("FK", "home_neighborhood_id", "INTEGER"),
        ("", "registered_at", "TIMESTAMP"),
        ("", "is_active", "BOOLEAN"),
    ], header_color="#3B4D61", body_color="#F7F9FB")

    draw_entity_box(ax, 5.45, 0.95, 4.0, 4.25, "ACCESSIBILITY_AUDIT", [
        ("PK", "audit_id", "SERIAL"),
        ("FK", "green_space_id", "INTEGER"),
        ("FK", "surveyor_id", "INTEGER"),
        ("", "audit_date", "DATE"),
        ("", "wheelchair_ramp_ok", "BOOLEAN"),
        ("", "pathway_slope_pct", "NUMERIC"),
        ("", "lighting / safety_score", "INT (1-5)"),
        ("", "overall_accessibility", "NUMERIC"),
        ("", "gnss_accuracy_m", "NUMERIC"),
        ("", "compliance_status", "VARCHAR(20)"),
    ], header_color="#2A6F97", body_color="#F3F9FD")

    draw_entity_box(ax, 10.0, 1.15, 3.55, 4.05, "CITIZEN_REPORT", [
        ("PK", "report_id", "SERIAL"),
        ("FK", "green_space_id", "INTEGER"),
        ("FK", "reporter_id", "INTEGER"),
        ("", "issue_category", "VARCHAR(40)"),
        ("", "severity_level", "VARCHAR(15)"),
        ("", "status", "VARCHAR(20)"),
        ("", "reported_at", "TIMESTAMP"),
        ("GEOM", "geom", "Point(4326)"),
        ("", "description", "TEXT"),
    ], header_color=C_AMBER_BORDER, body_color=C_LIGHT_AMBER)

    draw_entity_box(ax, 14.55, 0.95, 3.5, 4.25, "MAINTENANCE_ACTION", [
        ("PK", "action_id", "SERIAL"),
        ("FK", "green_space_id", "INTEGER"),
        ("FK", "report_id", "INTEGER"),
        ("FK", "audit_id", "INTEGER"),
        ("FK", "technician_id", "INTEGER"),
        ("", "action_type", "VARCHAR(50)"),
        ("", "work_status", "VARCHAR(20)"),
        ("", "started_at", "TIMESTAMP"),
        ("", "completed_at", "TIMESTAMP"),
        ("", "cost_try", "NUMERIC"),
    ], header_color="#744210", body_color="#FAF5F0")

    # Relationships
    draw_er_edge(ax, [(5.15, 9.15), (6.6, 9.15)], "contains", "1", "0..N",
                 label_offset=(0, 0.28), c1_offset=(0.24, -0.22), c2_offset=(-0.34, -0.22))

    draw_er_edge(ax, [(2.8, 10.85), (2.8, 11.16), (15.65, 11.16), (15.65, 10.85)],
                 "serves (SDG 11.2.1)", "1", "0..N",
                 label_offset=(0, 0.0), c1_offset=(0.24, 0.14), c2_offset=(-0.36, 0.14))

    draw_er_edge(ax, [(2.45, 7.1), (2.45, 4.8)], "resides / assigned", "1", "0..N",
                 label_offset=(0, 0), c1_offset=(0.25, -0.22), c2_offset=(0.35, 0.22))

    draw_er_edge(ax, [(7.8, 6.8), (7.8, 5.2)], "audited by", "1", "0..N",
                 label_offset=(0, 0), c1_offset=(0.24, -0.22), c2_offset=(0.32, 0.22))

    draw_er_edge(ax, [(10.55, 6.8), (10.55, 5.95), (11.77, 5.95), (11.77, 5.2)],
                 "receives", "1", "0..N",
                 label_offset=(0, 0.18), c1_offset=(0.24, -0.22), c2_offset=(0.32, 0.22))

    draw_er_edge(ax, [(11.8, 7.25), (12.6, 7.25), (12.6, 6.45), (16.3, 6.45), (16.3, 5.2)],
                 "maintained via", "1", "0..N",
                 label_offset=(0.65, 0.20), c1_offset=(0.25, 0.2), c2_offset=(0.34, 0.22))

    draw_er_edge(ax, [(4.4, 3.45), (5.45, 3.45)], "conducts", "1", "0..N",
                 label_offset=(0, 0.30), c1_offset=(0.20, -0.24), c2_offset=(-0.28, -0.24))

    draw_er_edge(ax, [(3.0, 1.35), (3.0, 0.48), (11.77, 0.48), (11.77, 1.15)],
                 "submits (Citizen)", "1", "0..N",
                 label_offset=(0.6, 0.0), c1_offset=(0.22, -0.18), c2_offset=(0.34, -0.22))

    draw_er_edge(ax, [(1.8, 1.35), (1.8, 0.14), (16.8, 0.14), (16.8, 0.95)],
                 "executes (Technician)", "1", "0..N",
                 label_offset=(2.5, 0.0), c1_offset=(0.22, -0.18), c2_offset=(0.34, -0.22))

    draw_er_edge(ax, [(13.55, 3.2), (14.55, 3.2)], "triggers", "0..1", "0..N",
                 label_offset=(0, 0.30), c1_offset=(0.24, -0.24), c2_offset=(-0.28, -0.24))

    draw_er_edge(ax, [(7.45, 0.95), (7.45, 0.74), (15.45, 0.74), (15.45, 0.95)],
                 "triggers (non-compliant)", "0..1", "0..N",
                 label_offset=(-0.2, 0.0), c1_offset=(0.28, -0.04), c2_offset=(-0.28, -0.04))

    # Spatial proximity note between GREEN_SPACE & TRANSIT_STOP
    ax.annotate(
        "", xy=(13.3, 8.95), xytext=(11.8, 8.95),
        arrowprops=dict(arrowstyle="<->", linestyle="--", color=C_TEAL, lw=1.4)
    )
    ax.text(12.55, 9.32, "ST_DWithin\n(<= 500 m)", fontsize=7.6, color=C_TEAL,
            fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="#E6FFFA", edgecolor=C_TEAL, lw=0.7))

    # Clean bottom legend bar
    ax.text(9.25, -0.18, "Legend:  PK = Primary Key   |   FK = Foreign Key   |   UK = Unique Key   |   GIS = PostGIS Geometry (EPSG:4326)   |   -- = Spatial Predicate",
            fontsize=8.3, color=C_MUTED, ha="center", va="center")

    save_fig(fig, "er_diagram")


# ---------------------------------------------------------------------------
# 2. UML CLASS DIAGRAM (Association, Inheritance IS-A, Aggregation HAS)
# ---------------------------------------------------------------------------
def draw_class_box(ax, x, y, w, h, title, attrs, methods, stereotype=None, header_color=C_NAVY, body_color="#F8FBFD"):
    rect = Rectangle((x, y), w, h, facecolor=body_color, edgecolor=header_color, linewidth=1.5, zorder=3)
    ax.add_patch(rect)
    hdr_h = 0.56 if stereotype else 0.42
    ax.add_patch(Rectangle((x, y + h - hdr_h), w, hdr_h, facecolor=header_color, edgecolor=header_color, zorder=4))
    if stereotype:
        ax.text(x + w / 2, y + h - 0.16, stereotype, color="#D6EAF8", fontsize=7.5,
                style="italic", ha="center", va="center", zorder=5)
        ax.text(x + w / 2, y + h - 0.39, title, color="white", fontsize=9.8,
                fontweight="bold", ha="center", va="center", zorder=5)
    else:
        ax.text(x + w / 2, y + h - hdr_h / 2, title, color="white", fontsize=9.8,
                fontweight="bold", ha="center", va="center", zorder=5)

    body_h = h - hdr_h
    attr_ratio = len(attrs) / max(len(attrs) + len(methods), 1)
    attr_h = body_h * max(0.35, min(0.70, attr_ratio))
    split_y = y + h - hdr_h - attr_h
    ax.plot([x, x + w], [split_y, split_y], color=header_color, linewidth=1.1, zorder=4)

    # Draw attrs
    if attrs:
        step = attr_h / len(attrs)
        for i, a in enumerate(attrs):
            ay = y + h - hdr_h - (i + 0.5) * step
            ax.text(x + 0.1, ay, a, fontsize=7.6, color=C_TEXT, ha="left", va="center", zorder=5, family="DejaVu Sans")

    # Draw methods
    meth_h = split_y - y
    if methods:
        step = meth_h / len(methods)
        for i, m in enumerate(methods):
            my = split_y - (i + 0.5) * step
            ax.text(x + 0.1, my, m, fontsize=7.5, color="#1A365D", ha="left", va="center", zorder=5, family="DejaVu Sans")


def draw_hollow_diamond(ax, tip_x, tip_y, direction="right", size=0.18):
    # Aggregation diamond (HAS-A)
    if direction == "right":
        pts = [(tip_x, tip_y), (tip_x + size, tip_y + size * 0.65),
               (tip_x + 2 * size, tip_y), (tip_x + size, tip_y - size * 0.65)]
    elif direction == "left":
        pts = [(tip_x, tip_y), (tip_x - size, tip_y + size * 0.65),
               (tip_x - 2 * size, tip_y), (tip_x - size, tip_y - size * 0.65)]
    elif direction == "down":
        pts = [(tip_x, tip_y), (tip_x - size * 0.65, tip_y - size),
               (tip_x, tip_y - 2 * size), (tip_x + size * 0.65, tip_y - size)]
    else:
        pts = [(tip_x, tip_y), (tip_x - size * 0.65, tip_y + size),
               (tip_x, tip_y + 2 * size), (tip_x + size * 0.65, tip_y + size)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor=C_NAVY, linewidth=1.4, zorder=6))


def draw_hollow_triangle(ax, tip_x, tip_y, direction="up", size=0.22):
    # Inheritance arrow (IS-A)
    if direction == "up":
        pts = [(tip_x, tip_y), (tip_x - size * 0.65, tip_y - size), (tip_x + size * 0.65, tip_y - size)]
    elif direction == "left":
        pts = [(tip_x, tip_y), (tip_x + size, tip_y + size * 0.65), (tip_x + size, tip_y - size * 0.65)]
    else:
        pts = [(tip_x, tip_y), (tip_x - size * 0.65, tip_y + size), (tip_x + size * 0.65, tip_y + size)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor=C_NAVY, linewidth=1.5, zorder=6))


def render_class_diagram():
    fig, ax = plt.subplots(figsize=(18, 12.2))
    ax.set_xlim(0, 18)
    ax.set_ylim(0, 12.4)
    ax.axis("off")

    ax.text(9.0, 12.02, "UML Class Diagram — Ankara GreenAccess GIS",
            fontsize=15.5, fontweight="bold", color=C_NAVY, ha="center", va="center")
    ax.text(9.0, 11.62, "Illustrating Aggregation (HAS), Inheritance (IS-A), and Multiplicity Associations across Geospatial & Operational Classes",
            fontsize=9.6, color=C_MUTED, ha="center", va="center")

    # Top row: Geospatial core classes (Neighborhood aggregates GreenSpace & TransitStop)
    draw_class_box(ax, 0.5, 8.2, 4.3, 3.0, "Neighborhood",
                   ["- neighborhoodId: int", "- name: String", "- districtName: String",
                    "- population: int", "- builtUpAreaM2: double", "- elderlyPct / disabledPct: double", "- geom: Point"],
                   ["+ calcGreenSpaceShare(): double", "+ calcPerCapitaGreenM2(): double", "+ calcVulnerabilityIndex(): double"],
                   header_color=C_NAVY)

    draw_class_box(ax, 6.2, 7.9, 4.9, 3.3, "GreenSpace",
                   ["- greenSpaceId: int", "- osmId: long", "- name: String", "- greenCategory: String",
                    "- areaM2: double", "- isPublicFree: boolean", "- wheelchairAccessible: boolean",
                    "- canopyCoverPct: double", "- geom: Geometry"],
                   ["+ calcTransitConnectivity(r): int", "+ getLatestAuditScore(): double", "+ isSDG1171Compliant(): boolean"],
                   header_color=C_GREEN, body_color=C_LIGHT_GREEN)

    draw_class_box(ax, 12.6, 8.35, 4.8, 2.85, "TransitStop",
                   ["- transitStopId: int", "- osmId: long", "- stopName: String",
                    "- transitType: String", "- wheelchairBoarding: boolean", "- operatorName: String", "- geom: Point"],
                   ["+ distanceToParkM(gs): double", "+ isAccessibleNode(): boolean"],
                   header_color=C_TEAL, body_color="#F0F9FA")

    # Aggregation (HAS): Neighborhood ◇--- GreenSpace
    ax.plot([4.8, 6.2], [9.7, 9.7], color=C_NAVY, lw=1.6, zorder=2)
    draw_hollow_diamond(ax, 4.8, 9.7, direction="right")
    ax.text(5.52, 10.02, "HAS\n(aggregates)", fontsize=7.5, fontweight="bold", color=C_NAVY, ha="center", va="center")
    ax.text(5.25, 9.46, "1", fontsize=8.2, fontweight="bold", color="#C53030", ha="center")
    ax.text(5.98, 9.46, "0..*", fontsize=8.2, fontweight="bold", color="#2B6CB0", ha="center")

    # Aggregation (HAS): Neighborhood ◇--- TransitStop (routed above GreenSpace)
    ax.plot([2.65, 2.65, 15.0, 15.0], [11.2, 11.42, 11.42, 11.2], color=C_NAVY, lw=1.4, zorder=2)
    draw_hollow_diamond(ax, 2.65, 11.2, direction="up", size=0.12)
    ax.text(8.8, 11.42, "HAS (aggregates transit stops)", fontsize=7.8, fontweight="bold", color=C_NAVY,
            ha="center", va="center", bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="#CBD5E0", lw=0.7))
    ax.text(14.7, 11.3, "0..*", fontsize=8.0, fontweight="bold", color="#2B6CB0")

    # Association: GreenSpace <-> TransitStop
    ax.plot([11.1, 12.6], [9.7, 9.7], color=C_TEAL, lw=1.4, linestyle="--", zorder=2)
    ax.text(11.85, 9.98, "servedWithin500m", fontsize=7.5, color=C_TEAL, fontweight="bold", ha="center")
    ax.text(11.3, 9.48, "*", fontsize=8.5, fontweight="bold", color=C_TEAL)
    ax.text(12.4, 9.48, "*", fontsize=8.5, fontweight="bold", color=C_TEAL)

    # Middle-Left: Abstract StakeholderUser + 4 Subclasses (IS-A Inheritance)
    draw_class_box(ax, 0.5, 4.7, 4.3, 2.45, "StakeholderUser",
                   ["# userId: int", "# userCode: String", "# role: String",
                    "# affiliationUnit: String", "# isActive: boolean"],
                   ["+ authenticate(): boolean", "+ getRole(): String"],
                   stereotype="<<abstract>>", header_color="#3B4D61", body_color="#F7F9FB")

    subclasses = [
        (0.4, 1.0, 2.75, 2.15, "Citizen", ["- consentGiven: bool"], ["+ searchParks(r)", "+ submitReport()"]),
        (3.45, 1.0, 2.95, 2.15, "FieldSurveyor", ["- gnssDeviceId: str"], ["+ recordAudit(gs)", "+ verifyOSMTag()"]),
        (6.7, 1.0, 3.05, 2.15, "UrbanPlanner", ["- department: str"], ["+ calcSDG1171()", "+ dispatchWork()"]),
        (10.05, 1.0, 3.15, 2.15, "MaintenanceTech", ["- crewCode: str"], ["+ updateStatus()", "+ logCostTry()"]),
    ]
    for sx, sy, sw, sh, stitle, sattrs, smeths in subclasses:
        draw_class_box(ax, sx, sy, sw, sh, stitle, sattrs, smeths, header_color="#4A6572", body_color="#F8FAFC")

    # Inheritance bus (IS-A)
    bus_y = 3.85
    ax.plot([2.65, 2.65], [4.7, bus_y], color=C_NAVY, lw=1.6, zorder=2)
    draw_hollow_triangle(ax, 2.65, 4.7, direction="up", size=0.22)
    ax.plot([1.77, 11.62], [bus_y, bus_y], color=C_NAVY, lw=1.6, zorder=2)
    for cx in [1.77, 4.92, 8.22, 11.62]:
        ax.plot([cx, cx], [bus_y, 3.15], color=C_NAVY, lw=1.5, zorder=2)
    ax.text(6.6, bus_y + 0.18, "Inheritance (IS-A)", fontsize=8.4, fontweight="bold", color=C_NAVY,
            ha="center", bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="#CBD5E0", lw=0.7))

    # Middle-Right: Operational Event Classes
    draw_class_box(ax, 5.7, 4.55, 3.65, 2.55, "AccessibilityAudit",
                   ["- auditId: int", "- auditDate: Date", "- wheelchairRampOk: bool",
                    "- pathwaySlopePct: double", "- lighting / safety: int", "- gnssAccuracyM: double"],
                   ["+ evaluateTS9111(): String", "+ calcScore(): double"],
                   header_color="#2A6F97", body_color="#F3F9FD")

    draw_class_box(ax, 9.8, 4.55, 3.55, 2.55, "CitizenReport",
                   ["- reportId: int", "- issueCategory: String", "- severityLevel: String",
                    "- status: String", "- reportedAt: DateTime", "- geom: Point"],
                   ["+ validateBounds(): bool", "+ transitionStatus(): void"],
                   header_color=C_AMBER_BORDER, body_color=C_LIGHT_AMBER)

    draw_class_box(ax, 13.85, 4.55, 3.65, 2.55, "MaintenanceAction",
                   ["- actionId: int", "- actionType: String", "- workStatus: String",
                    "- startedAt: DateTime", "- completedAt: DateTime", "- costTry: double"],
                   ["+ calcResolutionDays()", "+ closeTicket(): void"],
                   header_color="#744210", body_color="#FAF5F0")

    # SDG Engine Service Class (bottom-right)
    draw_class_box(ax, 13.85, 1.0, 3.65, 2.25, "SDGIndicatorEngine",
                   ["- thresholdWalkM: int = 400", "- thresholdTransitM: int = 500", "- targetPerCapitaM2: double = 10"],
                   ["+ computeSDG1171(): Table", "+ computeSDG1121(): Table", "+ detectGreenDeserts(): Map"],
                   stereotype="<<service>>", header_color="#1D4E89", body_color="#EBF4FF")

    # Associations between GreenSpace and Operational classes
    ax.plot([7.5, 7.5], [7.9, 7.1], color="#2A6F97", lw=1.4, zorder=2)
    ax.text(7.65, 7.5, "1 .. 0..*", fontsize=7.6, fontweight="bold", color="#2A6F97")

    ax.plot([9.8, 9.8, 11.55, 11.55], [7.9, 7.5, 7.5, 7.1], color=C_AMBER_BORDER, lw=1.4, zorder=2)
    ax.text(10.65, 7.64, "reported at (1..0..*)", fontsize=7.5, fontweight="bold", color=C_AMBER_BORDER, ha="center")

    ax.plot([11.1, 15.65, 15.65], [8.15, 8.15, 7.1], color="#744210", lw=1.4, zorder=2)
    ax.text(13.8, 7.95, "maintained via (1..0..*)", fontsize=7.5, fontweight="bold", color="#744210", ha="center")

    # CitizenReport -> MaintenanceAction
    ax.plot([13.35, 13.85], [5.85, 5.85], color="#744210", lw=1.4, zorder=2)
    ax.text(13.6, 6.12, "triggers", fontsize=7.2, fontweight="bold", color="#744210", ha="center",
            bbox=dict(boxstyle="round,pad=0.08", facecolor="white", edgecolor="none"))

    # UrbanPlanner -> SDGIndicatorEngine (dependency routed cleanly below MaintenanceTech)
    ax.plot([8.22, 8.22, 15.65], [1.0, 0.62, 0.62], color="#1D4E89", linestyle="--", lw=1.5, zorder=2)
    ax.annotate("", xy=(15.65, 1.0), xytext=(15.65, 0.62),
                arrowprops=dict(arrowstyle="-|>", linestyle="--", color="#1D4E89", lw=1.5, mutation_scale=12))
    ax.text(11.9, 0.62, "<<uses>> computes SDG indicators", fontsize=7.8, color="#1D4E89", fontweight="bold",
            ha="center", va="center", bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="#CBD5E0", lw=0.7))

    # Legend
    ax.text(9.0, 0.16, "UML Notation:   Hollow Diamond = Aggregation (HAS)   |   Hollow Triangle = Inheritance (IS-A)   |   Solid Line = Association   |   Dashed Arrow = Dependency / Spatial Link",
            fontsize=8.3, color=C_MUTED, ha="center", va="center")

    save_fig(fig, "class_diagram")


# ---------------------------------------------------------------------------
# 3. UML USE-CASE DIAGRAM (Actors, System Boundary, <<include>>, <<extend>>)
# ---------------------------------------------------------------------------
def draw_actor(ax, cx, cy, label, color=C_NAVY):
    # Stick figure UML actor
    head = Circle((cx, cy + 0.42), 0.16, facecolor="#FFFBEB", edgecolor=color, linewidth=1.6, zorder=5)
    ax.add_patch(head)
    ax.plot([cx, cx], [cy + 0.26, cy - 0.18], color=color, linewidth=1.8, zorder=5)  # torso
    ax.plot([cx - 0.26, cx + 0.26], [cy + 0.10, cy + 0.10], color=color, linewidth=1.8, zorder=5)  # arms
    ax.plot([cx, cx - 0.22], [cy - 0.18, cy - 0.50], color=color, linewidth=1.8, zorder=5)  # left leg
    ax.plot([cx, cx + 0.22], [cy - 0.18, cy - 0.50], color=color, linewidth=1.8, zorder=5)  # right leg
    ax.text(cx, cy - 0.72, label, fontsize=8.8, fontweight="bold", color=C_TEXT,
            ha="center", va="top", zorder=6)


def draw_use_case(ax, cx, cy, w, h, label, fill="#FFFFFF", edge=C_NAVY, text_color=C_TEXT):
    el = Ellipse((cx, cy), w, h, facecolor=fill, edgecolor=edge, linewidth=1.5, zorder=4)
    ax.add_patch(el)
    ax.text(cx, cy, label, fontsize=8.4, fontweight="bold", color=text_color,
            ha="center", va="center", zorder=5)


def render_use_case_diagram():
    fig, ax = plt.subplots(figsize=(17.5, 10.8))
    ax.set_xlim(0, 17.5)
    ax.set_ylim(0, 10.8)
    ax.axis("off")

    ax.text(8.75, 10.42, "UML Use-Case Diagram — Ankara GreenAccess GIS",
            fontsize=15.5, fontweight="bold", color=C_NAVY, ha="center", va="center")
    ax.text(8.75, 10.02, "Functional Requirements Linked to Stakeholders, <<include>> Mandatory Sub-Processes & <<extend>> Conditional Flows",
            fontsize=9.6, color=C_MUTED, ha="center", va="center")

    # System Boundary Box
    sys_box = FancyBboxPatch(
        (3.3, 0.7), 10.8, 8.9,
        boxstyle="round,pad=0.05,rounding_size=0.22",
        facecolor="#EBF4F8", edgecolor=C_NAVY, linewidth=2.0, zorder=1
    )
    ax.add_patch(sys_box)
    ax.text(8.7, 9.32, "Ankara GreenAccess GIS System Boundary", fontsize=11.5,
            fontweight="bold", color=C_NAVY, ha="center", va="center", zorder=2)

    # Actors (Left side: primary operational users; Right side: municipal/policy actors)
    draw_actor(ax, 1.5, 7.45, "Citizen /\nVulnerable Resident", color=C_GREEN)
    draw_actor(ax, 1.5, 4.35, "Field Geomatics\nSurveyor", color="#2A6F97")
    draw_actor(ax, 1.5, 1.75, "Maintenance\nTechnician", color="#744210")

    draw_actor(ax, 15.9, 6.75, "Urban Planner /\nGIS Analyst", color=C_NAVY)
    draw_actor(ax, 15.9, 3.15, "Policy Maker /\nUN SDG Reporter", color="#1D4E89")

    # Primary Use Cases (Left-Center column inside boundary)
    uc_coords = {
        "UC1": (6.2, 8.15, 3.9, 1.05, "UC-01: Search Verified\nAccessible Green Spaces"),
        "UC2": (6.2, 6.45, 3.9, 1.05, "UC-02: Submit Geotagged\nAccessibility / Hazard Report"),
        "UC3": (6.2, 4.55, 3.9, 1.05, "UC-03: Conduct GNSS\nField Accessibility Audit"),
        "UC5": (6.2, 1.85, 3.9, 1.05, "UC-05: Execute & Close\nMaintenance Work Order"),
        # Right-Center column inside boundary
        "UC4": (11.5, 5.55, 3.8, 1.05, "UC-04: Verify Report &\nDispatch Work Order"),
        "UC6": (11.5, 3.25, 3.9, 1.10, "UC-06: Compute UN SDG\n11.7.1 & 11.2.1 Indicators"),
        # Shared Included / Extended Use Cases
        "UC8": (11.5, 8.15, 3.7, 1.00, "Compute 300m / 400m /\n500m Spatial Buffers"),
        "UC7": (11.5, 1.45, 3.8, 1.00, "Validate Spatial Geometry\n& KVKK Data Consent"),
        "UC9": (8.9, 3.55, 3.2, 0.95, "Trigger Priority\nAccessibility Action"),
    }

    # Adjust positions cleanly so zero arrows cross ovals!
    uc_coords["UC7"] = (11.6, 6.75, 3.75, 0.95, "Validate Spatial Geometry\n& KVKK Data Consent")
    uc_coords["UC4"] = (11.6, 4.85, 3.75, 0.98, "UC-04: Verify Report &\nDispatch Work Order")
    uc_coords["UC9"] = (6.2, 3.20, 3.7, 0.92, "Trigger Priority\nAccessibility Intervention")
    uc_coords["UC6"] = (11.6, 2.85, 3.85, 1.05, "UC-06: Compute UN SDG\n11.7.1 & 11.2.1 Indicators")
    uc_coords["UC8"] = (11.6, 8.30, 3.75, 0.95, "Compute 300m / 400m /\n500m Spatial Buffers")

    for k, (cx, cy, w, h, lbl) in uc_coords.items():
        if k in ("UC7", "UC8"):
            draw_use_case(ax, cx, cy, w, h, lbl, fill="#F0FFF4", edge=C_GREEN, text_color=C_GREEN)
        elif k == "UC9":
            draw_use_case(ax, cx, cy, w, h, lbl, fill=C_LIGHT_AMBER, edge=C_AMBER_BORDER, text_color="#744210")
        else:
            draw_use_case(ax, cx, cy, w, h, lbl, fill="#FFFFFF", edge=C_NAVY, text_color=C_TEXT)

    # Actor <-> Use Case Associations
    def link(p1, p2, col=C_NAVY):
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, linewidth=1.45, zorder=2)

    link((1.85, 7.65), (4.25, 8.15), C_GREEN)   # Citizen -> UC1
    link((1.85, 7.25), (4.25, 6.45), C_GREEN)   # Citizen -> UC2
    link((1.85, 4.45), (4.25, 4.55), "#2A6F97") # Surveyor -> UC3
    link((1.85, 1.85), (4.25, 1.85), "#744210") # Tech -> UC5

    link((15.55, 6.95), (13.48, 4.95), C_NAVY)   # Planner -> UC4
    link((15.55, 6.72), (13.52, 3.05), C_NAVY)   # Planner -> UC6
    link((15.55, 3.15), (13.52, 2.85), "#1D4E89") # Policy -> UC6

    # <<include>> dashed arrows
    def dashed_rel(p1, p2, text, col, label_pos=None):
        ax.annotate("", xy=p2, xytext=p1,
                    arrowprops=dict(arrowstyle="-|>", linestyle="--", color=col, lw=1.35, mutation_scale=13),
                    zorder=5)
        mx = (p1[0] + p2[0]) / 2 if label_pos is None else label_pos[0]
        my = (p1[1] + p2[1]) / 2 if label_pos is None else label_pos[1]
        ax.text(mx, my, text, fontsize=7.6, fontweight="bold", color=col, ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.12", facecolor="#EBF4F8", edgecolor="none"))

    # UC1 --<<include>>--> UC8
    dashed_rel((8.15, 8.22), (9.72, 8.28), "<<include>>", C_GREEN, (8.95, 8.46))
    # UC2 --<<include>>--> UC7
    dashed_rel((8.15, 6.55), (9.72, 6.72), "<<include>>", C_GREEN, (8.95, 6.86))
    # UC3 --<<include>>--> UC7
    dashed_rel((7.75, 4.92), (10.15, 6.40), "<<include>>", C_GREEN, (9.05, 5.88))
    # UC6 --<<include>>--> UC8 (routed cleanly along right edge inside boundary)
    ax.plot([13.52, 13.85, 13.85], [3.10, 3.10, 8.30], color=C_GREEN, linestyle="--", lw=1.3, zorder=3)
    ax.annotate("", xy=(13.48, 8.30), xytext=(13.85, 8.30),
                arrowprops=dict(arrowstyle="-|>", linestyle="--", color=C_GREEN, lw=1.3, mutation_scale=13), zorder=5)
    ax.text(13.85, 7.15, "<<include>>", fontsize=7.5, fontweight="bold", color=C_GREEN, rotation=90,
            ha="center", va="center", zorder=6, bbox=dict(boxstyle="round,pad=0.1", facecolor="#EBF4F8", edgecolor="none"))

    # <<extend>> dashed arrows (Extension -> Base Use Case)
    # UC9 --<<extend>>--> UC3 (when audit is NON_COMPLIANT)
    dashed_rel((6.2, 3.66), (6.2, 4.02), "<<extend>>", C_AMBER_BORDER, (7.15, 3.84))
    # UC9 --<<extend>>--> UC4 (when severity is CRITICAL)
    dashed_rel((7.85, 3.45), (9.95, 4.55), "<<extend>>", C_AMBER_BORDER, (8.95, 4.18))

    # Footer legend
    ax.text(8.75, 0.28, "UML Notation:  Solid Line = Actor Association  |  Dashed Arrow <<include>> = Mandatory Sub-Use-Case  |  Dashed Arrow <<extend>> = Conditional Extension (Non-Compliant / Critical)",
            fontsize=8.2, color=C_MUTED, ha="center", va="center")

    save_fig(fig, "use_case_diagram")


# ---------------------------------------------------------------------------
# 4. UML SEQUENCE DIAGRAM (Time-Ordered Interaction with alt Combined Fragment)
# ---------------------------------------------------------------------------
def render_sequence_diagram():
    fig, ax = plt.subplots(figsize=(18, 11.4))
    ax.set_xlim(0, 18)
    ax.set_ylim(0, 11.4)
    ax.axis("off")

    ax.text(9.0, 11.02, "UML Sequence Diagram — Geotagged Accessibility Report & Maintenance Dispatch",
            fontsize=15.0, fontweight="bold", color=C_NAVY, ha="center", va="center")
    ax.text(9.0, 10.62, "Use-Case Oriented Time Sequence (UC-02 → UC-04 → UC-05 → UC-06) with Spatial Validation alt Fragment",
            fontsize=9.6, color=C_MUTED, ha="center", va="center")

    # Lifelines
    lifelines = [
        (1.3, ":Citizen", "actor", C_GREEN),
        (4.1, ":WebGISPortal", "obj", C_NAVY),
        (7.1, ":SpatialValidator", "obj", C_TEAL),
        (10.1, ":PostGISDatabase", "obj", "#2A6F97"),
        (13.1, ":PlannerConsole", "obj", C_AMBER_BORDER),
        (16.2, ":MaintenanceApp\n& SDGEngine", "obj", "#744210"),
    ]

    top_y = 9.55
    bot_y = 0.75

    for x, lbl, kind, col in lifelines:
        if kind == "actor":
            draw_actor(ax, x, top_y + 0.15, lbl, color=col)
            ax.plot([x, x], [top_y - 0.65, bot_y], linestyle="--", color="#718096", lw=1.2, zorder=1)
        else:
            box = FancyBboxPatch((x - 1.15, top_y - 0.25), 2.3, 0.72,
                                 boxstyle="round,pad=0.03,rounding_size=0.10",
                                 facecolor=col, edgecolor=col, zorder=4)
            ax.add_patch(box)
            ax.text(x, top_y + 0.11, lbl, color="white", fontsize=8.8, fontweight="bold",
                    ha="center", va="center", zorder=5)
            ax.plot([x, x], [top_y - 0.25, bot_y], linestyle="--", color="#718096", lw=1.2, zorder=1)

    # Activation bars
    bars = [
        (1.3, 1.0, 8.65, "#C6F6D5", C_GREEN),       # Citizen
        (4.1, 1.1, 8.55, "#BEE3F8", C_NAVY),        # Portal
        (7.1, 1.35, 8.05, "#B2F5EA", C_TEAL),       # Validator
        (10.1, 2.35, 7.65, "#D6EAF8", "#2A6F97"),   # PostGIS DB
        (13.1, 3.6, 5.25, "#FEFCBF", C_AMBER_BORDER),  # Planner
        (16.2, 2.45, 4.10, "#FED7D7", "#744210"),   # Maintenance & SDG
    ]
    for bx, y0, y1, fc, ec in bars:
        ax.add_patch(Rectangle((bx - 0.12, y0), 0.24, y1 - y0, facecolor=fc, edgecolor=ec, lw=1.2, zorder=3))

    # Helper for sequence messages
    def msg(x1, x2, y, text, dashed=False, color=C_TEXT, y_off=0.17):
        ls = "--" if dashed else "-"
        style = "->" if dashed else "-|>"
        x1_adj = x1 + (0.12 if x2 > x1 else -0.12)
        x2_adj = x2 - (0.12 if x2 > x1 else -0.12)
        ax.annotate("", xy=(x2_adj, y), xytext=(x1_adj, y),
                    arrowprops=dict(arrowstyle=style, linestyle=ls, color=color, lw=1.45, mutation_scale=12),
                    zorder=6)
        ax.text((x1_adj + x2_adj) / 2, y + y_off, text, fontsize=8.1, fontweight="bold" if not dashed else "normal",
                color=color, ha="center", va="center", zorder=7,
                bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="none", alpha=0.88))

    # Messages before alt
    msg(1.3, 4.1, 8.45, "1: submitReport(parkId, category, lat, lon, kvkkConsent)")
    msg(4.1, 7.1, 7.95, "1.1: verifyKVKKAndSpatialMatch(parkId, lat, lon)")
    msg(7.1, 10.1, 7.45, "1.1.1: ST_DWithin(reportPoint, parkGeom, 50m)")
    msg(10.1, 7.1, 6.95, "1.1.2: spatialMatchResult (boolean)", dashed=True, color=C_MUTED)

    # ALT combined fragment box
    alt_rect = Rectangle((0.65, 0.85), 16.7, 5.75, facecolor="none", edgecolor=C_NAVY, linewidth=1.6, zorder=4)
    ax.add_patch(alt_rect)
    # alt pentagon tab
    tab = Polygon([(0.65, 6.60), (1.75, 6.60), (1.75, 6.32), (1.52, 6.12), (0.65, 6.12)],
                  closed=True, facecolor=C_NAVY, edgecolor=C_NAVY, zorder=5)
    ax.add_patch(tab)
    ax.text(1.12, 6.36, "alt", color="white", fontsize=9.2, fontweight="bold", ha="center", va="center", zorder=6)

    # Guard 1
    ax.text(1.92, 6.35, "[point inside or <= 50m of mapped green space AND kvkkConsent = true]",
            fontsize=8.3, fontweight="bold", color=C_GREEN, ha="left", va="center", zorder=6)

    # Inside branch 1 (valid)
    msg(7.1, 4.1, 5.95, "1.2: validationOK(snappedGeom)", dashed=True, color=C_GREEN)
    msg(4.1, 10.1, 5.50, "1.2.1: INSERT INTO citizen_report (status='SUBMITTED')")
    msg(10.1, 4.1, 5.10, "1.2.2: return reportId", dashed=True, color=C_MUTED)
    msg(4.1, 1.3, 4.78, "1.2.3: displayConfirmation(reportId)", dashed=True, color=C_GREEN)
    msg(4.1, 13.1, 4.45, "1.3: notifyNewReport(reportId, severityLevel)")
    msg(13.1, 10.1, 4.02, "1.3.1: UPDATE report='VERIFIED' & INSERT maintenance_action")
    msg(13.1, 16.2, 3.60, "1.4: dispatchWorkOrder(actionId, parkGeom)")
    msg(16.2, 10.1, 3.12, "1.4.1: UPDATE action='COMPLETED', cost_try & report='RESOLVED'")
    msg(10.1, 16.2, 2.62, "1.5: recomputeSDG1171AccessibilityKPIs()", color="#1D4E89")

    # Divider dashed line for else branch
    ax.plot([0.65, 17.35], [2.25, 2.25], linestyle="--", color=C_NAVY, linewidth=1.3, zorder=5)
    ax.text(1.92, 2.02, "[outside mapped green space bounds OR missing KVKK consent]",
            fontsize=8.3, fontweight="bold", color="#C53030", ha="left", va="center", zorder=6)

    # Inside branch 2 (error)
    msg(7.1, 4.1, 1.48, "1.6: validationError('Outside mapped park / consent required')", dashed=True, color="#C53030")
    msg(4.1, 1.3, 1.06, "1.6.1: displayValidationError()", dashed=True, color="#C53030")

    save_fig(fig, "sequence_diagram")


if __name__ == "__main__":
    render_er_diagram()
    render_class_diagram()
    render_use_case_diagram()
    render_sequence_diagram()
    print("All 4 diagrams rendered successfully.")
