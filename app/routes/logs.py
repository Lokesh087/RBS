# app/routes/logs.py – Error Logs & System Diagnostics Routes
from flask import Blueprint, render_template, request
from app import login_required, roles_required
from database.db import get_connection
from quality.error_logger import get_all_logs

logs_bp = Blueprint("logs", __name__, url_prefix="/logs")


@logs_bp.route("")
@login_required
@roles_required("developer")
def index():
    level_filter = request.args.get("level", "ALL").upper()
    query = request.args.get("q", "").strip().lower()

    all_logs = get_all_logs(limit=250)

    total_count = len(all_logs)
    error_count = sum(1 for l in all_logs if l["level"] == "ERROR")
    warning_count = sum(1 for l in all_logs if l["level"] == "WARNING")
    info_count = sum(1 for l in all_logs if l["level"] == "INFO")

    filtered = all_logs
    if level_filter != "ALL":
        filtered = [l for l in filtered if l["level"] == level_filter]
    if query:
        filtered = [
            l for l in filtered
            if query in str(l["id"])
            or query in l["module"].lower()
            or query in l["message"].lower()
            or query in (l.get("details") or "").lower()
        ]

    return render_template(
        "logs.html",
        logs=filtered,
        level_filter=level_filter,
        search_query=query,
        total_count=total_count,
        error_count=error_count,
        warning_count=warning_count,
        info_count=info_count,
    )
