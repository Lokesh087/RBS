# app/routes/dashboard.py – Executive Dashboard
import datetime
import json
from flask import Blueprint, render_template
from app import login_required, roles_required
from database.db import get_connection
from modules.billing import get_dashboard_stats
from quality.error_logger import log_error

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
@login_required
@roles_required("developer", "owner", "manager", "counter", "chef", "waiter")
def dashboard():
    data = {
        "today_sales": 0.0,
        "bills_count": 0,
        "menu_count": 0,
        "customers_count": 0,
        "open_bugs_count": 0,
        "days": [],
        "day_sales": [],
        "day_bills": [],
        "open_orders_count": 0,
        "closed_orders_count": 0,
        "top_items": [],
        "recent_orders": [],
    }

    try:
        conn = get_connection()

        # Today sales & bills counts
        row = conn.execute("SELECT COALESCE(SUM(total), 0), COUNT(*) FROM bills WHERE DATE(created_at) = DATE('now')").fetchone()
        today_val = row[0] if row else 0.0
        today_bills_cnt = row[1] if row else 0

        tot_bills_row = conn.execute("SELECT COALESCE(SUM(total), 0), COUNT(*) FROM bills").fetchone()
        tot_val = tot_bills_row[0] if tot_bills_row else 0.0
        tot_bills_cnt = tot_bills_row[1] if tot_bills_row else 0

        data["today_sales"] = round(float(today_val), 2)
        data["bills_count"] = tot_bills_cnt

        # Counts
        data["menu_count"] = conn.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0]
        cust_cnt = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        data["customers_count"] = cust_cnt
        data["open_bugs_count"] = conn.execute("SELECT COUNT(*) FROM bug_tracker WHERE status = 'Open' AND is_sample=0").fetchone()[0]
        order_status = conn.execute(
            "SELECT SUM(CASE WHEN status='open' THEN 1 ELSE 0 END), SUM(CASE WHEN status='closed' THEN 1 ELSE 0 END) FROM orders"
        ).fetchone()
        data["open_orders_count"] = order_status[0] or 0
        data["closed_orders_count"] = order_status[1] or 0

        # Last 7 Days trend
        days = []
        day_sales = []
        day_bills = []
        for i in range(6, -1, -1):
            d = datetime.date.today() - datetime.timedelta(days=i)
            d_str = d.strftime("%b %d")
            days.append(d_str)

            iso_d = d.isoformat()
            s_row = conn.execute("SELECT COALESCE(SUM(total), 0), COUNT(*) FROM bills WHERE DATE(created_at) = ?", (iso_d,)).fetchone()
            val = s_row[0] if s_row else 0
            cnt = s_row[1] if s_row else 0
            day_sales.append(round(float(val), 2))
            day_bills.append(int(cnt))

        data["days"] = days
        data["day_sales"] = day_sales
        data["day_bills"] = day_bills

        # Top 5 Best Selling Items
        has_sold_items = conn.execute(
            "SELECT COUNT(*) FROM order_items oi JOIN bills b ON b.order_id=oi.order_id"
        ).fetchone()[0] > 0
        if has_sold_items:
            item_rows = conn.execute("""
                SELECT m.name, m.category,
                       SUM(oi.quantity) as orders_cnt,
                       ROUND(SUM(oi.quantity * oi.unit_price), 2) as rev
                FROM menu_items m
                JOIN order_items oi ON oi.menu_item_id = m.id
                JOIN bills b ON b.order_id = oi.order_id
                GROUP BY m.id
                ORDER BY orders_cnt DESC, rev DESC
                LIMIT 5
            """).fetchall()
            data["top_items"] = [dict(r) for r in item_rows]
        else:
            data["top_items"] = []

        # Recent orders
        order_rows = conn.execute("""
            SELECT o.id, o.status, o.created_at,
                   COALESCE(c.name, 'Walk-in Customer') as customer_name,
                   COALESCE(b.total, 0) as total
            FROM orders o
            LEFT JOIN customers c ON c.id = o.customer_id
            LEFT JOIN bills b ON b.order_id = o.id
            ORDER BY o.created_at DESC
            LIMIT 5
        """).fetchall()
        if order_rows:
            data["recent_orders"] = [dict(r) for r in order_rows]
        else:
            data["recent_orders"] = []

        conn.close()
    except Exception as e:
        log_error("Dashboard", "Failed to load dashboard data", str(e))

    return render_template(
        "dashboard.html",
        data=data,
        days_json=json.dumps(data["days"]),
        day_sales_json=json.dumps(data["day_sales"]),
        day_bills_json=json.dumps(data["day_bills"]),
    )
