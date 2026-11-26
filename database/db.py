# database/db.py
# Restaurant Billing System – Database Layer
# TQM Q09: Exception Handling + Error Logging

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "restaurant.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


def get_connection():
    """Return a new SQLite connection with row_factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Initialize the database from schema.sql and seed default data."""
    conn = get_connection()
    try:
        with open(SCHEMA_PATH, "r") as f:
            conn.executescript(f.read())
        _seed_defaults(conn)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise RuntimeError(f"DB init failed: {e}") from e
    finally:
        conn.close()


def _seed_defaults(conn):
    """Insert default admin user and sample menu items if empty."""
    cur = conn.cursor()

    # ── Seed the 6 role-based users ──────────────────────────────────────────
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        role_users = [
            # (username,    password,     role,        full_name)
            ("admin",      "admin123",   "developer", "System Administrator"),
            ("developer",  "dev123",     "developer", "Dev Admin"),
            ("owner",      "owner123",   "owner",     "Restaurant Owner"),
            ("chef",       "chef123",    "chef",      "Head Chef"),
            ("manager",    "manager123", "manager",   "Floor Manager"),
            ("counter",    "counter123", "counter",   "Billing Counter"),
            ("waiter",     "waiter123",  "waiter",    "Table Waiter"),
        ]
        cur.executemany(
            "INSERT INTO users (username, password, role, full_name) VALUES (?,?,?,?)",
            role_users,
        )

    # ── Seed kitchen inventory items ─────────────────────────────────────────
    cur.execute("SELECT COUNT(*) FROM kitchen_inventory")
    if cur.fetchone()[0] == 0:
        inv_items = [
            ("Wheat Flour",   "kg",   25.0,  5.0),
            ("Rice",          "kg",   30.0,  5.0),
            ("Tomatoes",      "kg",   10.0,  2.0),
            ("Onions",        "kg",   15.0,  3.0),
            ("Paneer",        "kg",    5.0,  1.0),
            ("Cooking Oil",   "litre", 8.0,  2.0),
            ("Butter",        "kg",    3.0,  0.5),
            ("Chicken",       "kg",    8.0,  2.0),
            ("Spice Mix",     "kg",    2.0,  0.5),
            ("Milk",          "litre",10.0,  3.0),
        ]
        cur.executemany(
            "INSERT INTO kitchen_inventory (item_name, unit, quantity, min_threshold) VALUES (?,?,?,?)",
            inv_items,
        )

    # Sample menu items
    cur.execute("SELECT COUNT(*) FROM menu_items")
    if cur.fetchone()[0] == 0:
        items = [
            ("Paneer Tikka",    "Starter",      180.0),
            ("Veg Burger",      "Fast Food",    120.0),
            ("Masala Dosa",     "South Indian", 100.0),
            ("Butter Naan",     "Bread",         40.0),
            ("Dal Makhani",     "Main Course",  160.0),
            ("Mango Lassi",     "Beverage",      80.0),
            ("Gulab Jamun",     "Dessert",       60.0),
            ("Cold Drink",      "Beverage",      50.0),
            ("Chicken Biryani", "Main Course",  250.0),
            ("Veg Fried Rice",  "Rice",         130.0),
        ]
        cur.executemany(
            "INSERT INTO menu_items (name, category, price) VALUES (?, ?, ?)", items
        )

    # Seed sample bugs for demonstration / Pareto
    cur.execute("SELECT COUNT(*) FROM bug_tracker")
    if cur.fetchone()[0] == 0:
        bugs = [
            ("BUG001", "Billing",    "Incorrect GST calculation",        "High",   "Fixed"),
            ("BUG002", "Menu",       "Negative price accepted",          "High",   "Fixed"),
            ("BUG003", "Order",      "Zero quantity accepted",           "High",   "Fixed"),
            ("BUG004", "Customer",   "Invalid phone number accepted",    "Medium", "Fixed"),
            ("BUG005", "Billing",    "Bill generated for empty order",   "High",   "Fixed"),
            ("BUG006", "Login",      "No error on wrong password",       "Medium", "Fixed"),
            ("BUG007", "Database",   "DB error not handled gracefully",  "High",   "Fixed"),
            ("BUG008", "Validation", "Empty item name allowed",          "Medium", "Fixed"),
            ("BUG009", "Billing",    "Subtotal not updated on remove",   "Medium", "Fixed"),
            ("BUG010", "Order",      "Duplicate order items merged",     "Low",    "Open"),
        ]
        cur.executemany(
            "INSERT INTO bug_tracker (bug_id, module, description, severity, status) VALUES (?,?,?,?,?)",
            bugs,
        )
