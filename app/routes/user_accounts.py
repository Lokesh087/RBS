"""Administrator-only account lifecycle controls."""
import hmac
import secrets

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app import login_required, roles_required
from modules.user_accounts import (
    USER_ROLES,
    create_user_account,
    get_account_link_options,
    list_user_accounts,
    reset_user_password,
    update_user_account,
)
from quality.error_logger import log_info

user_accounts_bp = Blueprint("user_accounts", __name__, url_prefix="/admin/users")


def _csrf_token():
    if "user_management_csrf" not in session:
        session["user_management_csrf"] = secrets.token_urlsafe(32)
    return session["user_management_csrf"]


def _check_csrf():
    expected = session.get("user_management_csrf", "")
    supplied = request.form.get("csrf_token", "")
    return bool(expected and supplied and hmac.compare_digest(expected, supplied))


@user_accounts_bp.route("", methods=["GET"])
@login_required
@roles_required("admin")
def index():
    return render_template(
        "user_accounts.html",
        users=list_user_accounts(),
        roles=USER_ROLES,
        link_options=get_account_link_options(),
        csrf_token=_csrf_token(),
        current_user_id=session["user"]["id"],
    )


@user_accounts_bp.route("/create", methods=["POST"])
@login_required
@roles_required("admin")
def create():
    if not _check_csrf():
        flash("Your form expired. Refresh the page and try again.", "danger")
        return redirect(url_for("user_accounts.index"))
    ok, message, user_id = create_user_account(
        request.form.get("username"), request.form.get("full_name"),
        request.form.get("password"), request.form.get("role"),
        request.form.get("customer_id"), request.form.get("supplier_id"),
    )
    flash(message, "success" if ok else "danger")
    if ok:
        log_info("User Admin", f"Administrator created account id={user_id}, role={request.form.get('role')}.")
    return redirect(url_for("user_accounts.index"))


@user_accounts_bp.route("/<int:user_id>/update", methods=["POST"])
@login_required
@roles_required("admin")
def update(user_id):
    if not _check_csrf():
        flash("Your form expired. Refresh the page and try again.", "danger")
        return redirect(url_for("user_accounts.index"))
    ok, message = update_user_account(
        session["user"]["id"], user_id,
        request.form.get("full_name"), request.form.get("role"),
        request.form.get("is_active") == "1",
        request.form.get("customer_id"), request.form.get("supplier_id"),
    )
    flash(message, "success" if ok else "danger")
    if ok:
        log_info("User Admin", f"Administrator updated account id={user_id}.")
    return redirect(url_for("user_accounts.index"))


@user_accounts_bp.route("/<int:user_id>/reset-password", methods=["POST"])
@login_required
@roles_required("admin")
def reset_password(user_id):
    if not _check_csrf():
        flash("Your form expired. Refresh the page and try again.", "danger")
        return redirect(url_for("user_accounts.index"))
    ok, message = reset_user_password(user_id, request.form.get("password"))
    flash(message, "success" if ok else "danger")
    if ok:
        log_info("User Admin", f"Administrator reset password for account id={user_id}.")
    return redirect(url_for("user_accounts.index"))
