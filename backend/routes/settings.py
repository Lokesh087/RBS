# app/routes/settings.py – System Settings and Database Management Routes
import json
import os
import shutil
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from app import login_required, roles_required
from app.config import Config
from database.db import DB_PATH
from quality.error_logger import log_info, log_error

settings_bp = Blueprint("settings", __name__, url_prefix="/settings")

DEFAULT_SETTINGS = {
    "restaurant_name": "Spice Garden",
    "tagline": "Good Food, Good Mood",
    "owner_name": "Lokesh Pargain",
    "contact": "+91 9876543210",
    "email": "spicegarden@gmail.com",
    "alt_contact": "+91 9123456780",
    "address": "123 Food Street, Pune, Maharashtra - 411001",
    "city": "Pune",
    "state": "Maharashtra",
    "pincode": "411001",
    "invoice_prefix": "INV-",
    "starting_number": "1001",
    "currency": "INR (₹)",
    "gst_enabled": True,
    "gst_rate": "5.0",
    "rounding_enabled": True,
    "theme": "Light (Green)",
}


def get_settings_dict():
    path = Config.SETTINGS_FILE
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                saved = json.load(f)
                res = DEFAULT_SETTINGS.copy()
                res.update(saved)
                return res
        except Exception:
            pass
    return DEFAULT_SETTINGS.copy()


@settings_bp.route("")
@login_required
@roles_required("developer", "owner", "manager")
def index():
    settings = get_settings_dict()
    return render_template("settings.html", settings=settings)


@settings_bp.route("/save", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def save():
    new_data = get_settings_dict()
    for field in [
        "restaurant_name", "tagline", "owner_name", "contact", "email",
        "alt_contact", "address", "city", "state", "pincode",
        "invoice_prefix", "starting_number", "currency", "gst_rate"
    ]:
        if field in request.form:
            new_data[field] = request.form.get(field, "").strip()

    new_data["gst_enabled"] = bool(request.form.get("gst_enabled"))
    new_data["rounding_enabled"] = bool(request.form.get("rounding_enabled"))

    try:
        with open(Config.SETTINGS_FILE, "w") as f:
            json.dump(new_data, f, indent=4)
        log_info("Settings", "System settings saved via web interface.")
        flash("System settings updated successfully!", "success")
    except Exception as e:
        log_error("Settings", "Failed to save settings via web", str(e))
        flash(f"Error saving settings: {e}", "danger")

    return redirect(url_for("settings.index"))


@settings_bp.route("/backup")
@login_required
@roles_required("developer", "owner")
def download_backup():
    try:
        import datetime
        now_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"spice_garden_backup_{now_str}.db"
        return send_file(DB_PATH, as_attachment=True, download_name=filename)
    except Exception as e:
        flash(f"Backup failed: {e}", "danger")
        return redirect(url_for("settings.index"))


@settings_bp.route("/restore", methods=["POST"])
@login_required
@roles_required("developer", "owner")
def upload_restore():
    if "backup_file" not in request.files:
        flash("No file uploaded.", "danger")
        return redirect(url_for("settings.index"))

    file = request.files["backup_file"]
    if file.filename == "":
        flash("No file selected.", "danger")
        return redirect(url_for("settings.index"))

    if not file.filename.endswith(".db"):
        flash("Invalid file format. Please upload a SQLite .db backup file.", "danger")
        return redirect(url_for("settings.index"))

    try:
        # Create temp backup of current first
        shutil.copy2(DB_PATH, DB_PATH + ".bak")
        file.save(DB_PATH)
        log_info("Settings", "Database restored successfully from user uploaded backup.")
        flash("Database restored successfully! All data updated.", "success")
    except Exception as e:
        log_error("Settings", "Database restore failed", str(e))
        flash(f"Restore failed: {e}", "danger")

    return redirect(url_for("settings.index"))
