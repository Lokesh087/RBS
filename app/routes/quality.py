# app/routes/quality.py – TQM Quality Reports and Defect Analytics Routes
import hmac
import json
import secrets
from io import BytesIO
from pathlib import Path
from flask import Blueprint, flash, redirect, render_template, request, send_file, session, url_for
from app import login_required, roles_required
from quality.bug_tracker import get_all_bugs, get_bug_summary_by_module
from quality.customer_feedback import feedback_summary
from quality.house_of_quality import MODULES, RELATIONSHIPS, VOICES, calculate_priorities
from database.db import get_connection

quality_bp = Blueprint("quality", __name__, url_prefix="/quality")


def _hoq_csrf_token():
    if "quality_hoq_csrf" not in session:
        session["quality_hoq_csrf"] = secrets.token_urlsafe(32)
    return session["quality_hoq_csrf"]


def _get_hoq_state(conn):
    importance = {row["voice_id"]: row["importance"] for row in conn.execute(
        "SELECT voice_id, importance FROM hoq_voice_importance"
    )}
    rel_rows = conn.execute(
        "SELECT voice_id, module_id, score FROM hoq_relationships"
    ).fetchall()
    relationships = {voice["id"]: {} for voice in VOICES}
    for row in rel_rows:
        relationships.setdefault(row["voice_id"], {})[row["module_id"]] = row["score"]
    for voice in VOICES:
        importance.setdefault(voice["id"], voice["importance"])
        for index, (module_id, _) in enumerate(MODULES):
            relationships.setdefault(voice["id"], {}).setdefault(
                module_id, RELATIONSHIPS[voice["id"]][index]
            )
    ordered_relationships = {
        voice["id"]: [relationships[voice["id"]][module_id] for module_id, _ in MODULES]
        for voice in VOICES
    }
    priorities, shares = calculate_priorities(importance, ordered_relationships)
    ranking = [
        {"id": module_id, "name": name, "priority": priorities[module_id], "share": shares[module_id]}
        for module_id, name in MODULES
    ]
    ranking.sort(key=lambda item: (-item["priority"], item["name"]))
    return importance, relationships, ranking


@quality_bp.route("")
@login_required
@roles_required("developer", "owner", "manager")
def index():
    tab = request.args.get("tab", "overview")
    if tab not in {"overview", "pareto", "fishbone", "fmea", "sipoc", "pdca", "ctq", "hoq"}:
        tab = "overview"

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
        customer_feedback_count = conn.execute("SELECT COUNT(*) FROM customer_feedback").fetchone()[0]
        hoq_importance, hoq_relationships, hoq_ranking = _get_hoq_state(conn)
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
        customer_feedback_count=customer_feedback_count,
        hoq_voices=VOICES,
        hoq_modules=MODULES,
        hoq_importance=hoq_importance,
        hoq_relationships=hoq_relationships,
        hoq_ranking=hoq_ranking,
        hoq_priorities_json=json.dumps([
            next(item["priority"] for item in hoq_ranking if item["id"] == module_id)
            for module_id, _ in MODULES
        ]),
        hoq_csrf_token=_hoq_csrf_token(),
        mod_summary_json=json.dumps(mod_summary),
        pareto_labels_json=json.dumps(pareto_labels),
        pareto_counts_json=json.dumps(pareto_counts),
        pareto_cum_pct_json=json.dumps(pareto_cum_pct),
    )


@quality_bp.route("/hoq", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def save_hoq():
    expected = session.get("quality_hoq_csrf", "")
    supplied = request.form.get("csrf_token", "")
    if not expected or not supplied or not hmac.compare_digest(expected, supplied):
        flash("The House of Quality form expired. Refresh and try again.", "danger")
        return redirect(url_for("quality.index", tab="hoq"))

    try:
        importance = {}
        relationships = {}
        for voice in VOICES:
            voice_id = voice["id"]
            score = int(request.form.get(f"importance_{voice_id}", ""))
            if score not in range(1, 6):
                raise ValueError("Importance scores must be from 1 to 5.")
            importance[voice_id] = score
            relationships[voice_id] = {}
            for module_id, _ in MODULES:
                value = int(request.form.get(f"rel_{voice_id}_{module_id}", ""))
                if value not in (0, 1, 3, 9):
                    raise ValueError("Relationship scores must be 0, 1, 3, or 9.")
                relationships[voice_id][module_id] = value
    except (TypeError, ValueError):
        flash("Enter an importance of 1–5 and relationships of 0, 1, 3, or 9 in every cell.", "danger")
        return redirect(url_for("quality.index", tab="hoq"))

    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        for voice_id, score in importance.items():
            conn.execute(
                """INSERT INTO hoq_voice_importance (voice_id, importance, updated_at)
                   VALUES (?, ?, CURRENT_TIMESTAMP)
                   ON CONFLICT(voice_id) DO UPDATE SET importance=excluded.importance,
                     updated_at=CURRENT_TIMESTAMP""",
                (voice_id, score),
            )
            for module_id, relationship in relationships[voice_id].items():
                conn.execute(
                    """INSERT INTO hoq_relationships (voice_id, module_id, score, updated_at)
                       VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                       ON CONFLICT(voice_id, module_id) DO UPDATE SET score=excluded.score,
                         updated_at=CURRENT_TIMESTAMP""",
                    (voice_id, module_id, relationship),
                )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    flash("House of Quality ratings saved. Module priorities have been recalculated.", "success")
    return redirect(url_for("quality.index", tab="hoq"))


@quality_bp.route("/workbook.xlsx", methods=["GET"])
@login_required
@roles_required("developer", "owner", "manager")
def download_hoq_workbook():
    """Export the review workbook with the currently saved HOQ ratings."""
    from openpyxl import load_workbook

    workbook_path = Path(__file__).resolve().parents[2] / "RBS_TQM_Teacher_Review_Workbook.xlsx"
    if not workbook_path.is_file():
        flash("The TQM workbook is not available in this project checkout.", "danger")
        return redirect(url_for("quality.index", tab="hoq"))

    conn = get_connection()
    try:
        importance, relationships, _ = _get_hoq_state(conn)
    finally:
        conn.close()

    workbook = load_workbook(workbook_path)
    sheet = workbook["House of Quality"]
    for row_number, voice in enumerate(VOICES, 5):
        voice_id = voice["id"]
        sheet.cell(row_number, 3, importance[voice_id])
        for column_number, (module_id, _) in enumerate(MODULES, 4):
            sheet.cell(row_number, column_number, relationships[voice_id][module_id])
    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return send_file(
        output,
        as_attachment=True,
        download_name="RBS_TQM_Teacher_Review_Workbook.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
