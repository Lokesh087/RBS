"""Admin-only account provisioning and access management."""
import re

from werkzeug.security import generate_password_hash

from database.db import get_connection

USER_ROLES = (
    "admin", "developer", "owner", "manager", "counter",
    "chef", "waiter", "customer", "supplier",
)
INTERNAL_ROLES = set(USER_ROLES) - {"customer", "supplier"}


def list_user_accounts() -> list[dict]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """SELECT u.id, u.username, u.full_name, u.role, u.is_active, u.created_at,
                      u.customer_id, c.name AS customer_name,
                      u.supplier_id, s.supplier_name
               FROM users u
               LEFT JOIN customers c ON c.id=u.customer_id
               LEFT JOIN suppliers s ON s.id=u.supplier_id
               ORDER BY CASE WHEN u.role='admin' THEN 0 ELSE 1 END, u.full_name, u.username"""
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_account_link_options() -> dict:
    conn = get_connection()
    try:
        customers = [dict(row) for row in conn.execute("SELECT id, name, phone FROM customers ORDER BY name")]
        suppliers = [dict(row) for row in conn.execute("SELECT id, supplier_name FROM suppliers ORDER BY supplier_name")]
        return {"customers": customers, "suppliers": suppliers}
    finally:
        conn.close()


def _validated_profile(username, full_name, role, customer_id=None, supplier_id=None):
    username = str(username or "").strip().lower()
    full_name = str(full_name or "").strip()
    role = str(role or "").strip().lower()
    if not re.fullmatch(r"[a-z0-9_.-]{3,32}", username):
        raise ValueError("Username must be 3–32 characters: letters, numbers, dot, dash, or underscore.")
    if not full_name or len(full_name) > 100:
        raise ValueError("Enter a name of 1–100 characters.")
    if role not in USER_ROLES:
        raise ValueError("Choose a valid role.")
    try:
        customer_id = int(customer_id) if customer_id else None
        supplier_id = int(supplier_id) if supplier_id else None
    except (TypeError, ValueError):
        raise ValueError("Choose a valid linked customer or supplier record.")
    if role == "customer" and not customer_id:
        raise ValueError("A customer login must be linked to a customer record.")
    if role == "supplier" and not supplier_id:
        raise ValueError("A supplier login must be linked to a supplier record.")
    if role != "customer":
        customer_id = None
    if role != "supplier":
        supplier_id = None
    return username, full_name, role, customer_id, supplier_id


def create_user_account(username, full_name, password, role, customer_id=None, supplier_id=None):
    try:
        profile = _validated_profile(username, full_name, role, customer_id, supplier_id)
        password = str(password or "")
        if len(password) < 12:
            raise ValueError("Set a temporary password with at least 12 characters.")
        conn = get_connection()
        try:
            if profile[3] and not conn.execute("SELECT 1 FROM customers WHERE id=?", (profile[3],)).fetchone():
                raise ValueError("The selected customer record does not exist.")
            if profile[4] and not conn.execute("SELECT 1 FROM suppliers WHERE id=?", (profile[4],)).fetchone():
                raise ValueError("The selected supplier record does not exist.")
            cur = conn.execute(
                """INSERT INTO users (username, password, role, full_name, customer_id, supplier_id)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (profile[0], generate_password_hash(password), profile[2], profile[1], profile[3], profile[4]),
            )
            conn.commit()
            return True, "Account created.", cur.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    except ValueError as exc:
        return False, str(exc), None
    except Exception as exc:
        if "UNIQUE constraint failed: users.username" in str(exc):
            return False, "That username is already in use.", None
        return False, "Unable to create this account.", None


def update_user_account(actor_id, user_id, full_name, role, is_active, customer_id=None, supplier_id=None):
    try:
        user_id = int(user_id)
        profile = _validated_profile("account", full_name, role, customer_id, supplier_id)
        active = bool(is_active)
        conn = get_connection()
        try:
            target = conn.execute("SELECT id, role, is_active FROM users WHERE id=?", (user_id,)).fetchone()
            if not target:
                raise ValueError("Account not found.")
            if user_id == int(actor_id) and (role != "admin" or not active):
                raise ValueError("You cannot remove or disable your own administrator access.")
            if target["role"] == "admin" and target["is_active"] and (role != "admin" or not active):
                active_admins = conn.execute(
                    "SELECT COUNT(*) FROM users WHERE role='admin' AND is_active=1"
                ).fetchone()[0]
                if active_admins <= 1:
                    raise ValueError("Keep at least one active administrator account.")
            if profile[3] and not conn.execute("SELECT 1 FROM customers WHERE id=?", (profile[3],)).fetchone():
                raise ValueError("The selected customer record does not exist.")
            if profile[4] and not conn.execute("SELECT 1 FROM suppliers WHERE id=?", (profile[4],)).fetchone():
                raise ValueError("The selected supplier record does not exist.")
            changed_access = role != target["role"] or int(active) != target["is_active"]
            conn.execute(
                """UPDATE users SET full_name=?, role=?, is_active=?, customer_id=?, supplier_id=?,
                   session_version=session_version+? WHERE id=?""",
                (profile[1], profile[2], int(active), profile[3], profile[4], int(changed_access), user_id),
            )
            conn.commit()
            return True, "Account updated."
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    except ValueError as exc:
        return False, str(exc)
    except Exception:
        return False, "Unable to update this account."


def reset_user_password(user_id, password):
    try:
        user_id = int(user_id)
        password = str(password or "")
        if len(password) < 12:
            raise ValueError("Set a temporary password with at least 12 characters.")
        conn = get_connection()
        try:
            row = conn.execute("SELECT id FROM users WHERE id=?", (user_id,)).fetchone()
            if not row:
                raise ValueError("Account not found.")
            conn.execute(
                "UPDATE users SET password=?, session_version=session_version+1 WHERE id=?",
                (generate_password_hash(password), user_id),
            )
            conn.commit()
            return True, "Password reset. The user's existing sessions have been invalidated."
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    except ValueError as exc:
        return False, str(exc)
    except Exception:
        return False, "Unable to reset this password."
