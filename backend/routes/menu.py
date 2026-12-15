# app/routes/menu.py – Menu Management Routes
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import login_required, roles_required
from modules.menu import (
    add_menu_item, get_all_menu_items,
    update_menu_item, delete_menu_item,
)

menu_bp = Blueprint("menu", __name__, url_prefix="/menu")

CATEGORIES = [
    "Starter", "Main Course", "Bread", "Rice",
    "South Indian", "Fast Food", "Beverage", "Dessert", "Other"
]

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


@menu_bp.route("")
@login_required
@roles_required("developer", "owner", "manager", "waiter")
def index():
    cat = request.args.get("category", "All")
    status = request.args.get("status", "All")
    query = request.args.get("q", "").strip().lower()

    items = get_all_menu_items()

    total_count = len(items)
    avail_count = sum(1 for i in items if i["available"])
    unavail_count = total_count - avail_count
    cats_count = len(set(i["category"] for i in items))

    # Apply filters
    filtered = items
    if cat != "All":
        filtered = [i for i in filtered if i["category"] == cat]
    if status == "Available":
        filtered = [i for i in filtered if i["available"] == 1]
    elif status == "Unavailable":
        filtered = [i for i in filtered if i["available"] == 0]
    if query:
        filtered = [i for i in filtered if query in i["name"].lower() or query in i["category"].lower()]

    # Attach image helper
    for item in filtered:
        item["image"] = get_dish_image_name(item["name"])

    return render_template(
        "menu.html",
        items=filtered,
        categories=CATEGORIES,
        selected_category=cat,
        selected_status=status,
        search_query=query,
        total_count=total_count,
        avail_count=avail_count,
        unavail_count=unavail_count,
        cats_count=cats_count,
    )


@menu_bp.route("/add", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def add():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    price = request.form.get("price", "").strip()

    ok, msg = add_menu_item(name, category, price)
    if ok:
        flash(msg, "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("menu.index"))


@menu_bp.route("/edit/<int:item_id>", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def edit(item_id):
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    price = request.form.get("price", "").strip()
    available = 1 if request.form.get("available") in ["1", "true", "on", "Available"] else 0

    ok, msg = update_menu_item(item_id, name, category, price, available)
    if ok:
        flash(msg, "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("menu.index"))


@menu_bp.route("/delete/<int:item_id>", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def delete(item_id):
    ok, msg = delete_menu_item(item_id)
    if ok:
        flash(msg, "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("menu.index"))


@menu_bp.route("/toggle/<int:item_id>", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def toggle(item_id):
    items = [i for i in get_all_menu_items() if i["id"] == item_id]
    if items:
        cur = items[0]
        new_avail = 0 if cur["available"] else 1
        ok, msg = update_menu_item(item_id, cur["name"], cur["category"], cur["price"], new_avail)
        return jsonify({"success": ok, "available": new_avail, "message": msg})
    return jsonify({"success": False, "message": "Item not found"}), 404
