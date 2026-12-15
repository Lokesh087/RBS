# app/routes/quality.py – TQM Quality Reports and Defect Analytics Routes
import json
from flask import Blueprint, render_template, request
from app import login_required, roles_required
from quality.bug_tracker import get_all_bugs, get_bug_summary_by_module
from quality.customer_feedback import feedback_summary
from database.db import get_connection

quality_bp = Blueprint("quality", __name__, url_prefix="/quality")


@quality_bp.route("")
@login_required
@roles_required("developer", "owner", "manager")
def index():
    tab = request.args.get("tab", "overview")

    bugs = get_all_bugs()
    total_count = len(bugs)
    resolved_count = sum(1 for b in bugs if b["status"] in ["Fixed", "Closed"])
    open_count = sum(1 for b in bugs if b["status"] == "Open")
    in_prog_count = sum(1 for b in bugs if b["status"] == "In Progress")

    res_rate = (resolved_count / total_count * 100) if total_count else 0.0

    # Module breakdown
    mod_summary = get_bug_summary_by_module()

    # Pareto data
    sorted_mods = sorted(mod_summary.items(), key=lambda x: x[1], reverse=True)
    pareto_labels = [m[0] for m in sorted_mods]
    pareto_counts = [m[1] for m in sorted_mods]
    tot_def = sum(pareto_counts) or 1

    cumsum = 0
    pareto_cum_pct = []
    for c in pareto_counts:
        cumsum += c
        pareto_cum_pct.append(round((cumsum / tot_def) * 100, 1))

    feedback = feedback_summary()
    conn = get_connection()
    try:
        resolution = conn.execute(
            """SELECT COUNT(*) AS sample_size,
                      ROUND(AVG((julianday(resolved_at)-julianday(reported_at))), 1) AS average_days
               FROM bug_tracker WHERE is_sample=0 AND resolved_at IS NOT NULL"""
        ).fetchone()
        action_count = conn.execute(
            """SELECT COUNT(*) FROM bug_tracker
               WHERE is_sample=0 AND TRIM(root_cause) != '' AND TRIM(corrective_action) != ''
                 AND TRIM(preventive_action) != '' AND TRIM(verification_notes) != ''"""
        ).fetchone()[0]
        root_causes = conn.execute(
            """SELECT root_cause, COUNT(*) AS count FROM bug_tracker
               WHERE is_sample=0 AND TRIM(root_cause) != ''
               GROUP BY root_cause ORDER BY count DESC LIMIT 5"""
        ).fetchall()
        supplier_voice = conn.execute(
            """SELECT COUNT(*) AS responses, ROUND(AVG(partnership_rating), 2) AS avg_rating,
                      SUM(CASE WHEN partnership_rating <= 2 THEN 1 ELSE 0 END) AS low_ratings
               FROM supplier_feedback"""
        ).fetchone()
    finally:
        conn.close()

    return render_template(
        "quality.html",
        active_tab=tab,
        bugs=bugs,
        total_count=total_count,
        resolved_count=resolved_count,
        open_count=open_count,
        in_prog_count=in_prog_count,
        res_rate=res_rate,
        feedback=feedback,
        resolution_sample_size=resolution["sample_size"],
        average_resolution_days=resolution["average_days"],
        action_count=action_count,
        root_causes=root_causes,
        supplier_voice=dict(supplier_voice),
        mod_summary_json=json.dumps(mod_summary),
        pareto_labels_json=json.dumps(pareto_labels),
        pareto_counts_json=json.dumps(pareto_counts),
        pareto_cum_pct_json=json.dumps(pareto_cum_pct),
    )
