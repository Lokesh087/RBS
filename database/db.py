# database/db.py
# Restaurant Billing System – Database Layer
# TQM Q09: Exception Handling + Error Logging

import sqlite3
import os
from functools import lru_cache
from datetime import datetime
from werkzeug.security import generate_password_hash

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
        _migrate_quality_schema(conn)
        _migrate_password_hashes(conn)
        _seed_defaults(conn)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise RuntimeError(f"DB init failed: {e}") from e
    finally:
        conn.close()


def _looks_like_password_hash(value: str) -> bool:
    return isinstance(value, str) and value.startswith(("scrypt:", "pbkdf2:"))


@lru_cache(maxsize=32)
def _seed_password_hash(password: str) -> str:
    """Hash classroom seed passwords once per process; never persist them in clear text."""
    return generate_password_hash(password)


def _migrate_password_hashes(conn):
    """Upgrade legacy plaintext credentials in existing databases in place."""
    for row in conn.execute("SELECT id, password FROM users").fetchall():
        if not _looks_like_password_hash(row["password"]):
            conn.execute(
                "UPDATE users SET password=? WHERE id=?",
                (generate_password_hash(row["password"]), row["id"]),
            )


def _migrate_quality_schema(conn):
    """Add CAPA fields to existing databases without losing defect history."""
    existing = {row[1] for row in conn.execute("PRAGMA table_info(bug_tracker)")}
    bug_columns = {
        "impact": "TEXT NOT NULL DEFAULT ''",
        "reporter": "TEXT NOT NULL DEFAULT ''",
        "owner": "TEXT NOT NULL DEFAULT ''",
        "root_cause": "TEXT NOT NULL DEFAULT ''",
        "corrective_action": "TEXT NOT NULL DEFAULT ''",
        "preventive_action": "TEXT NOT NULL DEFAULT ''",
        "verification_notes": "TEXT NOT NULL DEFAULT ''",
        "affected_version": "TEXT NOT NULL DEFAULT ''",
        "is_sample": "INTEGER NOT NULL DEFAULT 0",
    }
    for name, definition in bug_columns.items():
        if name not in existing:
            conn.execute(f"ALTER TABLE bug_tracker ADD COLUMN {name} {definition}")
    existing_users = {row[1] for row in conn.execute("PRAGMA table_info(users)")}
    for name, definition in {
        "customer_id": "INTEGER",
        "supplier_id": "INTEGER",
        "is_active": "INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))",
        "session_version": "INTEGER NOT NULL DEFAULT 0",
    }.items():
        if name not in existing_users:
            conn.execute(f"ALTER TABLE users ADD COLUMN {name} {definition}")
    # The original `admin` seed account used the developer role. Preserve its login
    # while upgrading it to the distinct system-administrator role.
    conn.execute("UPDATE users SET role='admin' WHERE username='admin' AND role='developer'")
    # The starter defects are examples for classroom/demo screens, not observed project defects.
    conn.execute("UPDATE bug_tracker SET is_sample=1 WHERE bug_id BETWEEN 'BUG001' AND 'BUG010'")


def _seed_defaults(conn):
    """Insert default admin user and sample menu items if empty."""
    cur = conn.cursor()

    # ── Seed the 6 role-based users ──────────────────────────────────────────
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        role_users = [
            # (username,    password,     role,        full_name)
            ("admin",      "admin123",   "admin",    "System Administrator"),
            ("developer",  "dev123",     "developer", "Dev Admin"),
            ("owner",      "owner123",   "owner",     "Restaurant Owner"),
            ("chef",       "chef123",    "chef",      "Head Chef"),
            ("manager",    "manager123", "manager",   "Floor Manager"),
            ("counter",    "counter123", "counter",   "Billing Counter"),
            ("waiter",     "waiter123",  "waiter",    "Table Waiter"),
        ]
        cur.executemany(
            "INSERT INTO users (username, password, role, full_name) VALUES (?,?,?,?)",
            [(username, _seed_password_hash(password), role, full_name)
             for username, password, role, full_name in role_users],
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
            "INSERT INTO bug_tracker (bug_id, module, description, severity, status, is_sample) VALUES (?,?,?,?,?,1)",
            bugs,
        )

    _seed_voc_portal_accounts(conn)
    _seed_house_of_quality(conn)


def _seed_house_of_quality(conn):
    """Install draft HOQ inputs once; later team edits must be preserved."""
    from quality.house_of_quality import MODULES, RELATIONSHIPS, VOICES

    for voice in VOICES:
        conn.execute(
            "INSERT OR IGNORE INTO hoq_voice_importance (voice_id, importance) VALUES (?, ?)",
            (voice["id"], voice["importance"]),
        )
        for (module_id, _), score in zip(MODULES, RELATIONSHIPS[voice["id"]]):
            conn.execute(
                """INSERT OR IGNORE INTO hoq_relationships (voice_id, module_id, score)
                   VALUES (?, ?, ?)""",
                (voice["id"], module_id, score),
            )


def _seed_voc_portal_accounts(conn):
    """Create demo guest and supplier portals for classroom VOC demonstrations."""
    customer = conn.execute(
        "SELECT id FROM customers WHERE phone=?", ("9000000001",)
    ).fetchone()
    if not customer:
        cur = conn.execute(
            "INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)",
            ("Demo Guest", "9000000001", "guest@example.test"),
        )
        customer_id = cur.lastrowid
    else:
        customer_id = customer["id"]

    supplier = conn.execute(
        "SELECT id FROM suppliers WHERE supplier_name=?", ("Fresh Farms Demo Supplier",)
    ).fetchone()
    if not supplier:
        cur = conn.execute(
            "INSERT INTO suppliers (supplier_name, contact_name, phone, email, category) VALUES (?, ?, ?, ?, ?)",
            ("Fresh Farms Demo Supplier", "Demo Contact", "9000000002", "supplier@example.test", "Produce"),
        )
        supplier_id = cur.lastrowid
    else:
        supplier_id = supplier["id"]

    conn.execute(
        """INSERT OR IGNORE INTO users (username, password, role, full_name, customer_id)
           VALUES ('customer', ?, 'customer', 'Demo Guest', ?)""",
        (_seed_password_hash("customer123"), customer_id),
    )
    conn.execute(
        """INSERT OR IGNORE INTO users (username, password, role, full_name, supplier_id)
           VALUES ('supplier', ?, 'supplier', 'Fresh Farms Demo Supplier', ?)""",
        (_seed_password_hash("supplier123"), supplier_id),
    )
