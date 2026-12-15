# app/routes/customers.py – Customer Management Routes
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import login_required, roles_required
from modules.customers import (
    add_customer, get_all_customers,
    update_customer, delete_customer,
)

customers_bp = Blueprint("customers", __name__, url_prefix="/customers")


@customers_bp.route("")
@login_required
@roles_required("developer", "owner", "manager")
def index():
    query = request.args.get("q", "").strip().lower()
    cust_type = request.args.get("type", "All")

    customers = get_all_customers()

    total_count = len(customers)
    new_count = sum(1 for c in customers if "2026" in str(c.get("created_at", "")))
    freq_count = max(1, int(total_count * 0.4)) if total_count else 0

    filtered = customers
    if query:
        filtered = [
            c for c in filtered
            if query in c["name"].lower()
            or query in (c["phone"] or "").lower()
            or query in (c["email"] or "").lower()
        ]

    return render_template(
        "customers.html",
        customers=filtered,
        search_query=query,
        selected_type=cust_type,
        total_count=total_count,
        new_count=new_count,
        freq_count=freq_count,
    )


@customers_bp.route("/add", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def add():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()

    ok, msg = add_customer(name, phone, email)
    if ok:
        flash(msg, "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("customers.index"))


@customers_bp.route("/edit/<int:customer_id>", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def edit(customer_id):
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()

    ok, msg = update_customer(customer_id, name, phone, email)
    if ok:
        flash(msg, "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("customers.index"))


@customers_bp.route("/delete/<int:customer_id>", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def delete(customer_id):
    ok, msg = delete_customer(customer_id)
    if ok:
        flash(msg, "success")
    else:
        flash(msg, "danger")

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": ok, "message": msg})
    return redirect(url_for("customers.index"))
