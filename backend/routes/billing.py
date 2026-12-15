# app/routes/billing.py – Billing and Invoice Generation Routes
# TQM Q09: Empty-order guard prevents billing without items (bug BUG005)
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import login_required, roles_required
from modules.billing import calculate_bill, save_bill, get_bill, format_bill_text
from modules.orders import get_all_orders, get_order_items
from database.db import get_connection
from quality.error_logger import log_error

billing_bp = Blueprint("billing", __name__, url_prefix="/billing")

# Roles allowed to generate/view bills
BILLING_ROLES = ("developer", "owner", "manager", "counter")


@billing_bp.route("")
@billing_bp.route("/<int:order_id>")
@login_required
@roles_required(*BILLING_ROLES)
def index(order_id=None):
    all_orders = get_all_orders()

    # Pre-select open order if available or provided
    selected_order = None
    if order_id:
        matches = [o for o in all_orders if o["id"] == order_id]
        if matches:
            selected_order = matches[0]
    elif all_orders:
        open_orders = [o for o in all_orders if o["status"] == "open"]
        if open_orders:
            selected_order = open_orders[0]
            order_id = selected_order["id"]

    bill_calc = None
    items = []
    already_billed = False

    if order_id:
        existing = get_bill(order_id)
        if existing:
            bill_calc = existing
            items = existing.get("items", [])
            already_billed = True
        else:
            ok, res = calculate_bill(order_id)
            if ok:
                bill_calc = res
                items = res.get("items", [])
            else:
                items = get_order_items(order_id)

    formatted_text = ""
    if bill_calc and items:
        formatted_text = format_bill_text(bill_calc, restaurant_name="SPICE GARDEN RESTAURANT")

    return render_template(
        "billing.html",
        orders=all_orders,
        selected_order_id=order_id,
        selected_order=selected_order,
        bill_calc=bill_calc,
        items=items,
        already_billed=already_billed,
        formatted_text=formatted_text,
    )


@billing_bp.route("/generate/<int:order_id>", methods=["POST"])
@login_required
@roles_required(*BILLING_ROLES)
def generate(order_id):
    # ── Q09 Empty-Order Guard (BUG005 prevention) ───────────────────────────
    items = get_order_items(order_id)
    if not items:
        log_error("Billing", f"Attempted to generate bill for empty Order #{order_id}")
        flash(
            f"❌ Order #{order_id} has no items. Please add items before generating a bill.",
            "danger",
        )
        return redirect(url_for("billing.index", order_id=order_id))
    # ────────────────────────────────────────────────────────────────────────
    ok, msg = save_bill(order_id)
    if ok:
        flash(f"✅ Invoice generated and saved successfully for Order #{order_id}!", "success")
        return redirect(url_for("billing.index", order_id=order_id))
    else:
        flash(msg, "danger")
        return redirect(url_for("billing.index", order_id=order_id))


@billing_bp.route("/print/<int:order_id>")
@login_required
@roles_required(*BILLING_ROLES)
def print_invoice(order_id):
    bill = get_bill(order_id)
    if not bill:
        ok, res = calculate_bill(order_id)
        if ok:
            bill = res
        else:
            flash("Could not find bill details for printing.", "danger")
            return redirect(url_for("billing.index", order_id=order_id))

    return render_template("print_invoice.html", bill=bill)
