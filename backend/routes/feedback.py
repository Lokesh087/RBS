from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from quality.customer_feedback import ISSUE_CATEGORIES, submit_feedback
from database.db import get_connection

feedback_bp = Blueprint("feedback", __name__, url_prefix="/feedback")


@feedback_bp.route("/<int:order_id>", methods=["GET", "POST"])
def order_feedback(order_id):
    user = session.get("user")
    if user and user.get("role") == "supplier":
        abort(403)
    conn = get_connection()
    try:
        has_bill = conn.execute("SELECT 1 FROM bills WHERE order_id=?", (order_id,)).fetchone()
        owns_order = conn.execute(
            "SELECT 1 FROM orders WHERE id=? AND customer_id=?",
            (order_id, user.get("customer_id") if user else None),
        ).fetchone()
    finally:
        conn.close()
    if not has_bill or (user and user.get("role") == "customer" and not owns_order):
        abort(404)

    if request.method == "POST":
        ok, message = submit_feedback(
            order_id,
            request.form.get("overall_rating"),
            request.form.get("order_accuracy"),
            request.form.get("billing_accuracy"),
            request.form.get("service_speed"),
            request.form.get("issue_category", "None"),
            request.form.get("comment", ""),
        )
        if ok:
            return render_template("feedback.html", submitted=True)
        flash(message, "danger")

    conn = get_connection()
    try:
        existing = conn.execute("SELECT 1 FROM customer_feedback WHERE order_id=?", (order_id,)).fetchone()
    finally:
        conn.close()
    return render_template("feedback.html", submitted=bool(existing), order_id=order_id,
                           issue_categories=ISSUE_CATEGORIES)
