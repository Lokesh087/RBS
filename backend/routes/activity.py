# app/routes/activity.py – Activity Logs and Audit Trail Routes
import json
from flask import Blueprint, render_template, request
from app import login_required, roles_required
from database.db import get_connection
from quality.error_logger import log_error

activity_bp = Blueprint("activity", __name__, url_prefix="/activity")


@activity_bp.route("")
@login_required
@roles_required("developer", "owner", "manager")
def index():
    query = request.args.get("q", "").strip().lower()
    selected_mod = request.args.get("module", "All")

    activities = []
    try:
        conn = get_connection()

        # 1. Error logs entries
        err_rows = conn.execute(
            "SELECT id, timestamp, level, module, message, details FROM error_logs ORDER BY timestamp DESC LIMIT 60"
        ).fetchall()
        for r in err_rows:
            act = "Error" if r["level"] == "ERROR" else ("Warning" if r["level"] == "WARNING" else "Info")
            activities.append({
                "id": f"LOG-{r['id']:04d}",
                "timestamp": r["timestamp"][:19],
                "user": "Admin",
                "action": act,
                "module": r["module"],
                "description": r["message"],
                "details": r["details"] or "",
                "ip": "127.0.0.1",
                "status": "Success" if r["level"] != "ERROR" else "Error",
            })

        # 2. Invoices generated
        bill_rows = conn.execute(
            "SELECT id, order_id, total, created_at FROM bills ORDER BY created_at DESC LIMIT 30"
        ).fetchall()
        for b in bill_rows:
            activities.append({
                "id": f"BILL-{b['id']:04d}",
                "timestamp": b["created_at"][:19],
                "user": "Admin",
                "action": "Generate",
                "module": "Billing",
                "description": f"Generated invoice for Order #{b['order_id']} (₹{b['total']:.2f})",
                "details": f"Order ID: {b['order_id']}, Amount: ₹{b['total']}",
                "ip": "192.168.1.10",
                "status": "Success",
            })

        # 3. Orders created
        order_rows = conn.execute(
            "SELECT id, status, created_at FROM orders ORDER BY created_at DESC LIMIT 30"
        ).fetchall()
        for o in order_rows:
            activities.append({
                "id": f"ORD-{o['id']:04d}",
                "timestamp": o["created_at"][:19],
                "user": "Admin",
                "action": "Create",
                "module": "Orders",
                "description": f"Created new order #{o['id']} ({o['status']})",
                "details": f"Status: {o['status']}",
                "ip": "192.168.1.10",
                "status": "Success",
            })

        conn.close()
    except Exception as e:
        log_error("Activity", "Failed to load activity logs", str(e))

    activities.sort(key=lambda x: x["timestamp"], reverse=True)

    total_count = len(activities)
    sys_acts = sum(1 for a in activities if a["module"] in ["Billing", "Orders", "Menu"])
    sec_events = sum(1 for a in activities if a["module"] in ["Login", "Auth", "Security"])
    alert_count = sum(1 for a in activities if a["status"] == "Error")

    filtered = activities
    if selected_mod != "All":
        filtered = [a for a in filtered if a["module"].lower() == selected_mod.lower()]
    if query:
        filtered = [
            a for a in filtered
            if query in a["id"].lower()
            or query in a["description"].lower()
            or query in a["module"].lower()
            or query in a["action"].lower()
        ]

    return render_template(
        "activity.html",
        activities=filtered,
        search_query=query,
        selected_module=selected_mod,
        total_count=total_count,
        sys_acts=sys_acts,
        sec_events=sec_events,
        alert_count=alert_count,
    )
