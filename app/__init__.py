# app/__init__.py – Flask Application Factory
import os
import functools
from flask import Flask, session, redirect, url_for, request, render_template, flash, abort

from app.config import Config
from database.db import get_connection, init_db
from quality.error_logger import log_info, log_error

# ── Role hierarchy ────────────────────────────────────────────────────────────
# developer  → sees everything (full admin)
# owner      → sees everything except developer tools
# manager    → orders, billing, customers, menu, reports
# counter    → orders + billing only
# chef       → kitchen inventory only
# waiter     → new orders + view menu

ROLE_WEIGHTS = {
    "admin":     110,
    "developer": 100,
    "owner":      90,
    "manager":    70,
    "counter":    50,
    "chef":       40,
    "waiter":     30,
    "customer":   20,
    "supplier":   20,
}


def _refresh_session_user():
    """Revalidate account status and role on every protected request."""
    active = session.get("user")
    if not active or not active.get("id"):
        return False
    conn = get_connection()
    try:
        user = conn.execute(
            "SELECT id, username, role, customer_id, supplier_id, is_active, session_version FROM users WHERE id=?",
            (active["id"],),
        ).fetchone()
    finally:
        conn.close()
    if not user or not user["is_active"] or user["session_version"] != active.get("session_version", 0):
        session.clear()
        return False
    session["user"] = dict(user)
    return True


def home_endpoint_for_role(role):
    """Return the dedicated landing page for the signed-in stakeholder."""
    if role == "customer":
        return "customer_portal.index"
    if role == "supplier":
        return "supplier_portal.index"
    return "dashboard.dashboard"


def login_required(view):
    """View decorator ensuring user is authenticated."""
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if not _refresh_session_user():
            return redirect(url_for("auth.login", next=request.path))
        return view(**kwargs)
    return wrapped_view


def roles_required(*allowed_roles):
    """Decorator restricting a view to specific roles.
    Usage:  @roles_required('developer', 'owner', 'manager')
    """
    def decorator(view):
        @functools.wraps(view)
        def wrapped_view(**kwargs):
            if not _refresh_session_user():
                return redirect(url_for("auth.login", next=request.path))
            user_role = session["user"].get("role", "")
            has_access = user_role in allowed_roles or (
                user_role == "admin" and any(role in allowed_roles for role in ("admin", "developer"))
            )
            if not has_access:
                flash(
                    f"🔒 Access Denied. Your role ({user_role.title()}) does not "
                    f"have permission to view this page.",
                    "danger",
                )
                return redirect(url_for(home_endpoint_for_role(user_role)))
            return view(**kwargs)
        return wrapped_view
    return decorator


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure database is initialised
    try:
        init_db()
        log_info("WebApp", "Database verified and ready.")
    except Exception as e:
        log_error("WebApp", "Database init failed on web startup", str(e))

    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.menu import menu_bp
    from app.routes.customers import customers_bp
    from app.routes.orders import orders_bp
    from app.routes.billing import billing_bp
    from app.routes.billing_history import billing_history_bp
    from app.routes.settings import settings_bp
    from app.routes.activity import activity_bp
    from app.routes.bugs import bugs_bp
    from app.routes.quality import quality_bp
    from app.routes.logs import logs_bp
    from app.routes.inventory import inventory_bp
    from app.routes.feedback import feedback_bp
    from app.routes.customer_portal import customer_portal_bp
    from app.routes.supplier_portal import supplier_portal_bp
    from app.routes.user_accounts import user_accounts_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(billing_bp)
    app.register_blueprint(billing_history_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(activity_bp)
    app.register_blueprint(bugs_bp)
    app.register_blueprint(quality_bp)
    app.register_blueprint(logs_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(customer_portal_bp)
    app.register_blueprint(supplier_portal_bp)
    app.register_blueprint(user_accounts_bp)

    # Context processor for templates
    @app.context_processor
    def inject_globals():
        from app.routes.settings import get_settings_dict
        settings = get_settings_dict()
        return {
            "current_user": session.get("user"),
            "restaurant_settings": settings,
            "active_endpoint": request.endpoint or "",
        }

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        log_error("WebApp", "Internal Server Error 500", str(e))
        return render_template("500.html", error=str(e)), 500

    return app
