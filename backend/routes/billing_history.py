# app/routes/billing_history.py – Invoices & Past Bills Ledger
import datetime
from flask import Blueprint, render_template, request
from app import login_required, roles_required
from database.db import get_connection
from modules.orders import get_order_items
from modules.billing import format_bill_text

billing_history_bp = Blueprint("billing_history", __name__, url_prefix="/billing-history")


@billing_history_bp.route("")
@login_required
@roles_required("developer", "owner", "manager", "counter")
def index():
    query = request.args.get("q", "").strip().lower()

    bills = []
    try:
        conn = get_connection()
        sql = """
            SELECT b.id, b.order_id, b.subtotal, b.gst_rate, b.gst_amount, b.total, b.created_at,
                   COALESCE(c.name, 'Walk-in') AS customer_name
            FROM bills b
            LEFT JOIN orders o ON o.id = b.order_id
            LEFT JOIN customers c ON c.id = o.customer_id
            ORDER BY b.created_at DESC
        """
        rows = conn.execute(sql).fetchall()
        conn.close()
        bills = [dict(r) for r in rows]
    except Exception:
        bills = []

    total_count = len(bills)
    total_revenue = sum(b["total"] for b in bills)
    avg_invoice = (total_revenue / total_count) if total_count else 0.0

    today_str = datetime.date.today().isoformat()
    today_count = sum(1 for b in bills if str(b["created_at"]).startswith(today_str))

    filtered = bills
    if query:
        filtered = [
            b for b in filtered
            if query in f"inv-{b['id']:04d}".lower()
            or query in str(b["order_id"])
            or query in b["customer_name"].lower()
        ]

    return render_template(
        "billing_history.html",
        bills=filtered,
        search_query=query,
        total_count=total_count,
        total_revenue=total_revenue,
        avg_invoice=avg_invoice,
        today_count=today_count,
    )
