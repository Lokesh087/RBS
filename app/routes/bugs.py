# app/routes/bugs.py – Bug Tracker Routes (Q09 Quality Goal)
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import login_required
from quality.bug_tracker import (
    add_bug, get_all_bugs, update_bug_status, delete_bug,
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

    bugs = get_all_bugs()

    total_count = len(bugs)
    open_count = sum(1 for b in bugs if b["status"] == "Open")
    in_prog_count = sum(1 for b in bugs if b["status"] == "In Progress")
    fixed_count = sum(1 for b in bugs if b["status"] in ["Fixed", "Closed"])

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
    next_id = f"BUG{total_count + 1:03d}"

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
        open_count=open_count,
        in_prog_count=in_prog_count,
        fixed_count=fixed_count,
        next_id=next_id,
    )


@bugs_bp.route("/add", methods=["POST"])
@login_required
def add():
    bug_id = request.form.get("bug_id", "").strip()
    module = request.form.get("module", "").strip()
    desc = request.form.get("description", "").strip()
    sev = request.form.get("severity", "High").strip()
    status = request.form.get("status", "Open").strip()

    if not bug_id or not desc:
        flash("Bug ID and Description are required fields.", "danger")
        return redirect(url_for("bugs.index"))

    ok, msg = add_bug(bug_id, module, desc, sev, status)
    if ok:
        flash(f"Defect {bug_id} reported successfully!", "success")
    else:
        flash(f"Error: {msg}", "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("bugs.index"))


@bugs_bp.route("/update-status/<bug_id>", methods=["POST"])
@login_required
def update_status(bug_id):
    status = request.form.get("status", "Open")
    ok, msg = update_bug_status(bug_id, status)
    if ok:
        flash(f"Status for {bug_id} updated to {status}.", "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("bugs.index"))


@bugs_bp.route("/delete/<bug_id>", methods=["POST"])
@login_required
def delete(bug_id):
    ok, msg = delete_bug(bug_id)
    if ok:
        flash(f"Defect {bug_id} deleted successfully.", "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("bugs.index"))
