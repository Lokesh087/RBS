# app/routes/bugs.py – Bug Tracker Routes (Q09 Quality Goal)
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import login_required, roles_required
from quality.bug_tracker import (
    add_bug, get_all_bugs, get_bug_history, update_bug_status, update_bug_actions, delete_bug,
)

bugs_bp = Blueprint("bugs", __name__, url_prefix="/bugs")

MODULES = ["Billing", "Menu", "Orders", "Customer", "Login", "Settings", "Database", "UI"]
SEVERITIES = ["High", "Medium", "Low"]
STATUSES = ["Open", "In Progress", "Fixed", "Closed"]


@bugs_bp.route("")
@login_required
def index():
    query = request.args.get("q", "").strip().lower()
    mod = request.args.get("module", "All")
    sev = request.args.get("severity", "All")

    bugs = get_all_bugs(include_samples=True)

    real_bugs = [b for b in bugs if not b.get("is_sample", 0)]
    total_count = len(real_bugs)
    sample_count = len(bugs) - total_count
    open_count = sum(1 for b in real_bugs if b["status"] == "Open")
    in_prog_count = sum(1 for b in real_bugs if b["status"] == "In Progress")
    fixed_count = sum(1 for b in real_bugs if b["status"] in ["Fixed", "Closed"])

    filtered = bugs
    if mod != "All":
        filtered = [b for b in filtered if b["module"] == mod]
    if sev != "All":
        filtered = [b for b in filtered if b["severity"] == sev]
    if query:
        filtered = [
            b for b in filtered
            if query in b["bug_id"].lower()
            or query in b["description"].lower()
            or query in b["module"].lower()
        ]

    # Suggest next bug ID
    next_id = f"BUG{len(bugs) + 1:03d}"

    return render_template(
        "bugs.html",
        bugs=filtered,
        modules=MODULES,
        severities=SEVERITIES,
        statuses=STATUSES,
        search_query=query,
        selected_module=mod,
        selected_severity=sev,
        total_count=total_count,
        sample_count=sample_count,
        open_count=open_count,
        in_prog_count=in_prog_count,
        fixed_count=fixed_count,
        next_id=next_id,
        history_by_bug={b["bug_id"]: get_bug_history(b["bug_id"]) for b in filtered},
    )


@bugs_bp.route("/add", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def add():
    bug_id = request.form.get("bug_id", "").strip()
    module = request.form.get("module", "").strip()
    desc = request.form.get("description", "").strip()
    sev = request.form.get("severity", "High").strip()
    status = "Open"
    if module not in MODULES or sev not in SEVERITIES:
        flash("Choose a valid module and severity.", "danger")
        return redirect(url_for("bugs.index"))

    if not bug_id or not desc:
        flash("Bug ID and Description are required fields.", "danger")
        return redirect(url_for("bugs.index"))

    from flask import session
    reporter = session.get("user", {}).get("username", "")
    ok, msg = add_bug(bug_id, module, desc, sev, status, reporter)
    if ok:
        flash(f"Defect {bug_id} reported successfully!", "success")
    else:
        flash(f"Error: {msg}", "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("bugs.index"))


@bugs_bp.route("/update-status/<bug_id>", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def update_status(bug_id):
    status = request.form.get("status", "Open")
    from flask import session
    ok, msg = update_bug_status(bug_id, status, session.get("user", {}).get("username", ""))
    if ok:
        flash(f"Status for {bug_id} updated to {status}.", "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("bugs.index"))


@bugs_bp.route("/update-actions/<bug_id>", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def update_actions(bug_id):
    from flask import session
    ok, msg = update_bug_actions(
        bug_id,
        request.form.get("impact"), request.form.get("owner"),
        request.form.get("root_cause"), request.form.get("corrective_action"),
        request.form.get("preventive_action"), request.form.get("verification_notes"),
        request.form.get("affected_version"),
        session.get("user", {}).get("username", ""),
    )
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("bugs.index"))


@bugs_bp.route("/delete/<bug_id>", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def delete(bug_id):
    ok, msg = delete_bug(bug_id)
    if ok:
        flash(f"Defect {bug_id} deleted successfully.", "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("bugs.index"))
