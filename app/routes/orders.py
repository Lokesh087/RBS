# app/routes/orders.py – Order Management Routes
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import login_required, roles_required
from modules.orders import (
    create_order, add_order_item, remove_order_item,
    get_order_items, get_all_orders, delete_order, decrement_order_item,
    clear_order_items,
)
from modules.menu import get_all_menu_items
from modules.customers import get_all_customers

orders_bp = Blueprint("orders", __name__, url_prefix="/orders")
ORDER_ROLES = ("developer", "owner", "manager", "counter", "waiter")

DISH_ASSETS = {
    "paneer": "paneer_butter_masala.png",
    "biryani": "veg_biryani.png",
    "rice": "veg_biryani.png",
    "dosa": "masala_dosa.png",
    "pasta": "pasta.png",
    "dal": "pasta.png",
    "coffee": "cold_coffee.png",
    "drink": "cold_coffee.png",
    "lassi": "cold_coffee.png",
    "burger": "french_fries.png",
    "fries": "french_fries.png",
    "sandwich": "french_fries.png",
}


def get_dish_image_name(name):
    low = name.lower()
    for k, v in DISH_ASSETS.items():
        if k in low:
            return v
    return "paneer_butter_masala.png"


@orders_bp.route("")
@orders_bp.route("/<int:order_id>")
@login_required
@roles_required(*ORDER_ROLES)
def index(order_id=None):
    all_orders = get_all_orders()
    menu_items = get_all_menu_items(available_only=True)
    customers = get_all_customers()

    for item in menu_items:
        item["image"] = get_dish_image_name(item["name"])

    # If no specific order selected, find the latest open order or select None
    active_order = None
    if order_id:
        matching = [o for o in all_orders if o["id"] == order_id]
        if matching:
            active_order = matching[0]
    elif all_orders:
        open_orders = [o for o in all_orders if o["status"] == "open"]
        if open_orders:
            active_order = open_orders[0]
            order_id = active_order["id"]
        else:
            active_order = all_orders[0]
            order_id = active_order["id"]

    order_items = []
    subtotal = 0.0
    tax = 0.0
    total = 0.0

    if order_id:
        order_items = get_order_items(order_id)
        subtotal = sum(i["line_total"] for i in order_items)
        tax = round(subtotal * 0.05, 2)
        total = round(subtotal + tax, 2)

    return render_template(
        "orders.html",
        orders=all_orders,
        active_order_id=order_id,
        active_order=active_order,
        order_items=order_items,
        menu_items=menu_items,
        customers=customers,
        subtotal=subtotal,
        tax=tax,
        total=total,
    )


@orders_bp.route("/create", methods=["POST"])
@login_required
@roles_required(*ORDER_ROLES)
def create():
    cust_id = request.form.get("customer_id")
    cust_id = int(cust_id) if cust_id and cust_id.isdigit() else None

    ok, res = create_order(cust_id)
    if ok:
        flash(f"New Order #{res} created successfully!", "success")
        return redirect(url_for("orders.index", order_id=res))
    else:
        flash(f"Error creating order: {res}", "danger")
        return redirect(url_for("orders.index"))


@orders_bp.route("/<int:order_id>/add-item", methods=["POST"])
@login_required
@roles_required(*ORDER_ROLES)
def add_item(order_id):
    menu_item_id = request.form.get("menu_item_id")
    quantity = request.form.get("quantity", 1)
    if not menu_item_id or not str(menu_item_id).isdigit():
        ok, msg = False, "❌ Please select a valid menu item."
    else:
        # The business layer reads the authoritative menu price from SQLite.
        ok, msg = add_order_item(order_id, int(menu_item_id), quantity)

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        items = get_order_items(order_id)
        subtotal = sum(i["line_total"] for i in items)
        tax = round(subtotal * 0.05, 2)
        return jsonify({
            "success": ok,
            "message": msg,
            "items": items,
            "subtotal": subtotal,
            "tax": tax,
            "total": round(subtotal + tax, 2),
        })

    if not ok:
        flash(msg, "danger")
    return redirect(url_for("orders.index", order_id=order_id))


@orders_bp.route("/<int:order_id>/remove-item/<int:item_id>", methods=["POST"])
@login_required
@roles_required(*ORDER_ROLES)
def remove_item(order_id, item_id):
    ok, msg = remove_order_item(item_id, order_id=order_id)
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        items = get_order_items(order_id)
        subtotal = sum(i["line_total"] for i in items)
        tax = round(subtotal * 0.05, 2)
        return jsonify({
            "success": ok,
            "message": msg,
            "items": items,
            "subtotal": subtotal,
            "tax": tax,
            "total": round(subtotal + tax, 2),
        })
    return redirect(url_for("orders.index", order_id=order_id))


@orders_bp.route("/<int:order_id>/decrement-item/<int:item_id>", methods=["POST"])
@login_required
@roles_required(*ORDER_ROLES)
def decrement_item(order_id, item_id):
    ok, msg = decrement_order_item(order_id, item_id)

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        items = get_order_items(order_id)
        subtotal = sum(i["line_total"] for i in items)
        tax = round(subtotal * 0.05, 2)
        return jsonify({
            "success": ok,
            "message": msg,
            "items": items,
            "subtotal": subtotal,
            "tax": tax,
            "total": round(subtotal + tax, 2),
        })
    if not ok:
        flash(msg, "danger")
    return redirect(url_for("orders.index", order_id=order_id))


@orders_bp.route("/<int:order_id>/clear", methods=["POST"])
@login_required
@roles_required(*ORDER_ROLES)
def clear(order_id):
    ok, msg = clear_order_items(order_id)
    flash(msg if ok else f"Unable to clear Order #{order_id}: {msg}", "info" if ok else "danger")
    return redirect(url_for("orders.index", order_id=order_id))


@orders_bp.route("/<int:order_id>/delete", methods=["POST"])
@login_required
@roles_required(*ORDER_ROLES)
def delete(order_id):
    ok, msg = delete_order(order_id)
    if ok:
        flash(f"Order #{order_id} deleted successfully.", "success")
    else:
        flash(msg, "danger")
    return redirect(url_for("orders.index"))
