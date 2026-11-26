# app/config.py – Application Configuration
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "spice-garden-super-secret-key-2026-tqm-q09")
    DB_PATH = os.path.join(BASE_DIR, "restaurant.db")
    SETTINGS_FILE = os.path.join(BASE_DIR, "settings_config.json")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
