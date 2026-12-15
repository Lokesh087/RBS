from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from app import login_required, roles_required
from database.db import get_connection
from modules.menu import get_all_menu_items
from modules.orders import add_order_item, create_order, delete_order, get_order_items
from quality.validator import ValidationError, require_positive_int

customer_portal_bp = Blueprint("customer_portal", __name__, url_prefix="/customer-portal")


@customer_portal_bp.route("", methods=["GET", "POST"])
@login_required
@roles_required("customer")
def index():
    customer_id = session["user"].get("customer_id")
    if not customer_id:
        abort(403)

    if request.method == "POST":
        item_ids = request.form.getlist("menu_item_id")
        quantities = request.form.getlist("quantity")
        available = {str(item["id"]): item for item in get_all_menu_items(available_only=True)}
        try:
            if not item_ids or len(item_ids) != len(quantities) or len(item_ids) > 20:
                raise ValidationError("Select at least one item and no more than 20 order lines.")
            lines = []
            for item_id, quantity in zip(item_ids, quantities):
                if item_id not in available:
                    raise ValidationError("A selected menu item is no longer available. Refresh and try again.")
                lines.append((int(item_id), require_positive_int(quantity, "Quantity"), available[item_id]["price"]))
        except (ValidationError, ValueError) as exc:
            flash(str(exc), "danger")
            return redirect(url_for("customer_portal.index"))

        ok, result = create_order(customer_id)
        if not ok:
            flash(str(result), "danger")
            return redirect(url_for("customer_portal.index"))
        order_id = result
        for item_id, quantity, price in lines:
            ok, message = add_order_item(order_id, item_id, quantity, price)
            if not ok:
                delete_order(order_id)
                flash(message, "danger")
                return redirect(url_for("customer_portal.index"))
        flash(f"Order #{order_id} sent to the restaurant team.", "success")
        return redirect(url_for("customer_portal.index"))

    menu = get_all_menu_items(available_only=True)
    conn = get_connection()
    try:
        orders = conn.execute(
            """SELECT o.id, o.status, o.created_at, b.total, b.created_at AS billed_at,
                      f.id AS feedback_id
               FROM orders o
               LEFT JOIN bills b ON b.order_id=o.id
               LEFT JOIN customer_feedback f ON f.order_id=o.id
               WHERE o.customer_id=? ORDER BY o.created_at DESC LIMIT 25""",
            (customer_id,),
        ).fetchall()
    finally:
        conn.close()
    order_rows = [dict(row) for row in orders]
    for order in order_rows:
        order["items"] = get_order_items(order["id"])
    return render_template("customer_portal.html", menu=menu, orders=order_rows)
