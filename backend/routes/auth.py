# app/routes/auth.py – Authentication Routes
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database.db import get_connection
from quality.validator import validate_login, ValidationError
from quality.error_logger import log_info, log_error

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for("dashboard.dashboard"))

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
                "SELECT * FROM users WHERE username=? AND password=?",
                (creds["username"], creds["password"]),
            ).fetchone()
            conn.close()

            if user:
                session.clear()
                session["user"] = {
                    "id": user["id"],
                    "username": user["username"],
                    "role": user["role"],
                }
                log_info("Auth", f"User '{username}' logged in successfully via web interface.")
                next_page = request.args.get("next")
                if next_page and next_page.startswith("/"):
                    return redirect(next_page)
                return redirect(url_for("dashboard.dashboard"))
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
