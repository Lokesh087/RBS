# app/routes/inventory.py – Kitchen Inventory Management (Chef only)
# TQM Q09: Role-Based Access + Validation + Exception Handling

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import login_required, roles_required
from database.db import get_connection
from quality.validator import require_non_empty, require_positive_float, require_positive_int, ValidationError
from quality.error_logger import log_info, log_error

inventory_bp = Blueprint("inventory", __name__, url_prefix="/inventory")

ALLOWED_ROLES = ("developer", "owner", "manager", "chef")


# ── Helper ─────────────────────────────────────────────────────────────────────

def get_all_inventory():
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM kitchen_inventory ORDER BY item_name"
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception as e:
        log_error("Inventory", "Failed to fetch inventory", str(e))
        return []


# ── Routes ─────────────────────────────────────────────────────────────────────

@inventory_bp.route("")
@inventory_bp.route("/")
@login_required
@roles_required(*ALLOWED_ROLES)
def index():
    items = get_all_inventory()
    low_stock = [i for i in items if i["quantity"] <= i["min_threshold"]]
    return render_template("inventory.html", items=items, low_stock_count=len(low_stock))


@inventory_bp.route("/add", methods=["POST"])
@login_required
@roles_required(*ALLOWED_ROLES)
def add():
    name = request.form.get("item_name", "")
    unit = request.form.get("unit", "kg")
    qty = request.form.get("quantity", 0)
    threshold = request.form.get("min_threshold", 1)
    try:
        name = require_non_empty(name, "Item Name")
        unit = require_non_empty(unit, "Unit")
        qty = require_positive_float(qty, "Quantity")
        threshold = require_positive_float(threshold, "Minimum Threshold")

        conn = get_connection()
        conn.execute(
            "INSERT INTO kitchen_inventory (item_name, unit, quantity, min_threshold) VALUES (?,?,?,?)",
            (name, unit, qty, threshold),
        )
        conn.commit()
        conn.close()
        log_info("Inventory", f"Added item '{name}' qty={qty} {unit}")
        flash(f"✅ Item '{name}' added to inventory.", "success")
    except ValidationError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        log_error("Inventory", "Failed to add inventory item", str(e))
        flash("⚠️ Could not add item. It may already exist.", "danger")
    return redirect(url_for("inventory.index"))


@inventory_bp.route("/use/<int:item_id>", methods=["POST"])
@login_required
@roles_required(*ALLOWED_ROLES)
def use_item(item_id):
    """Chef marks quantity as used (reduces stock)."""
    qty_used = request.form.get("qty_used", 0)
    try:
        qty_used = require_positive_float(qty_used, "Quantity Used")
        conn = get_connection()
        row = conn.execute("SELECT * FROM kitchen_inventory WHERE id=?", (item_id,)).fetchone()
        if not row:
            flash("❌ Item not found.", "danger")
            conn.close()
            return redirect(url_for("inventory.index"))
        new_qty = round(row["quantity"] - qty_used, 3)
        if new_qty < 0:
            flash(f"❌ Cannot use {qty_used} {row['unit']} – only {row['quantity']} available.", "danger")
            conn.close()
            return redirect(url_for("inventory.index"))
        conn.execute(
            "UPDATE kitchen_inventory SET quantity=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (new_qty, item_id),
        )
        conn.commit()
        conn.close()
        log_info("Inventory", f"Used {qty_used} of item id={item_id}. Remaining: {new_qty}")
        flash(f"✅ Used {qty_used} {row['unit']}. Remaining: {new_qty} {row['unit']}.", "success")
    except ValidationError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        log_error("Inventory", "Failed to update usage", str(e))
        flash("⚠️ Could not update stock.", "danger")
    return redirect(url_for("inventory.index"))


@inventory_bp.route("/restock/<int:item_id>", methods=["POST"])
@login_required
@roles_required(*ALLOWED_ROLES)
def restock(item_id):
    """Add stock to an existing item."""
    qty_add = request.form.get("qty_add", 0)
    try:
        qty_add = require_positive_float(qty_add, "Quantity to Add")
        conn = get_connection()
        conn.execute(
            "UPDATE kitchen_inventory SET quantity=quantity+?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (qty_add, item_id),
        )
        conn.commit()
        conn.close()
        log_info("Inventory", f"Restocked item id={item_id} by {qty_add}")
        flash(f"✅ Restocked by {qty_add}.", "success")
    except ValidationError as ve:
        flash(str(ve), "danger")
    except Exception as e:
        log_error("Inventory", "Failed to restock item", str(e))
        flash("⚠️ Could not restock.", "danger")
    return redirect(url_for("inventory.index"))


@inventory_bp.route("/delete/<int:item_id>", methods=["POST"])
@login_required
@roles_required(*ALLOWED_ROLES)
def delete(item_id):
    try:
        conn = get_connection()
        conn.execute("DELETE FROM kitchen_inventory WHERE id=?", (item_id,))
        conn.commit()
        conn.close()
        log_info("Inventory", f"Deleted inventory item id={item_id}")
        flash("✅ Item removed from inventory.", "success")
    except Exception as e:
        log_error("Inventory", "Failed to delete inventory item", str(e))
        flash("⚠️ Could not delete item.", "danger")
    return redirect(url_for("inventory.index"))


@inventory_bp.route("/api")
@login_required
@roles_required(*ALLOWED_ROLES)
def api_inventory():
    """JSON endpoint for dashboard widget."""
    items = get_all_inventory()
    return jsonify(items)
