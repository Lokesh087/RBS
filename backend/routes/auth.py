# app/routes/auth.py – Authentication Routes
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import hmac
from urllib.parse import urlsplit
from werkzeug.security import check_password_hash, generate_password_hash
from database.db import get_connection
from quality.validator import validate_login, ValidationError
from quality.error_logger import log_info, log_error
from app import home_endpoint_for_role

auth_bp = Blueprint("auth", __name__)


def _is_safe_next_url(target):
    """Allow local absolute paths only; reject protocol-relative and backslash URLs."""
    if not target or not target.startswith("/") or target.startswith("//") or "\\" in target:
        return False
    parsed = urlsplit(target)
    return not parsed.scheme and not parsed.netloc


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for(home_endpoint_for_role(session["user"].get("role"))))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # Q09 Feature 1 – Strict Validation
        try:
            creds = validate_login(username, password)
        except ValidationError as ve:
            error = str(ve)
            return render_template("login.html", error=error, username=username)

        # Database Check
        try:
            conn = get_connection()
            user = conn.execute(
                "SELECT * FROM users WHERE username=? AND is_active=1",
                (creds["username"],),
            ).fetchone()
            if user:
                stored_password = user["password"]
                if stored_password.startswith(("scrypt:", "pbkdf2:")):
                    password_matches = check_password_hash(stored_password, creds["password"])
                else:
                    # Compatibility for a row added by older code after startup.
                    password_matches = hmac.compare_digest(stored_password, creds["password"])
                    if password_matches:
                        conn.execute(
                            "UPDATE users SET password=? WHERE id=?",
                            (generate_password_hash(creds["password"]), user["id"]),
                        )
                        conn.commit()
                if not password_matches:
                    user = None
            conn.close()

            if user:
                session.clear()
                session["user"] = {
                    "id": user["id"],
                    "username": user["username"],
                    "role": user["role"],
                    "customer_id": user["customer_id"],
                    "supplier_id": user["supplier_id"],
                    "session_version": user["session_version"],
                }
                log_info("Auth", f"User '{username}' logged in successfully via web interface.")
                next_page = request.args.get("next")
                if _is_safe_next_url(next_page):
                    return redirect(next_page)
                return redirect(url_for(home_endpoint_for_role(user["role"])))
            else:
                log_error("Auth", f"Failed web login attempt for username '{username}'")
                error = "❌ Invalid username or password. Please try again."
        except Exception as e:
            log_error("Auth", "Database exception during login", str(e))
            error = "⚠️ Database error. Please try again later."

    return render_template("login.html", error=error)


@auth_bp.route("/logout")
def logout():
    uname = session.get("user", {}).get("username", "Guest")
    session.clear()
    log_info("Auth", f"User '{uname}' logged out.")
    return redirect(url_for("auth.login"))
