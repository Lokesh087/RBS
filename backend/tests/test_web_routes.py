# tests/test_web_routes.py – Comprehensive Tests for Flask Web Application
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from modules.menu import add_menu_item, get_all_menu_items
from modules.customers import add_customer
from modules.orders import create_order, add_order_item, get_order_items


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False
    with app.test_client() as client:
        yield client


@pytest.fixture
def auth_client(client):
    # Perform login
    response = client.post("/login", data={
        "username": "admin",
        "password": "admin123"
    }, follow_redirects=True)
    assert response.status_code == 200
    return client


class TestAuthentication:
    def test_seed_password_is_hashed(self):
        from database.db import get_connection
        from werkzeug.security import check_password_hash

        conn = get_connection()
        stored = conn.execute("SELECT password FROM users WHERE username='admin'").fetchone()[0]
        conn.close()

        assert stored != "admin123"
        assert check_password_hash(stored, "admin123")

    def test_database_init_migrates_legacy_plaintext_password(self, client):
        from database.db import get_connection, init_db
        from werkzeug.security import check_password_hash

        conn = get_connection()
        conn.execute("UPDATE users SET password='legacy-pass' WHERE username='admin'")
        conn.commit()
        conn.close()

        init_db()

        conn = get_connection()
        stored = conn.execute("SELECT password FROM users WHERE username='admin'").fetchone()[0]
        conn.close()
        assert stored != "legacy-pass"
        assert check_password_hash(stored, "legacy-pass")
        response = client.post("/login", data={"username": "admin", "password": "legacy-pass"})
        assert response.status_code == 302

    def test_login_page_renders(self, client):
        res = client.get("/login")
        assert res.status_code == 200
        assert b"Spice Garden" in res.data
        assert b"Good Food" in res.data
        assert b"Brings People" in res.data

    def test_login_invalid_credentials(self, client):
        res = client.post("/login", data={
            "username": "wronguser",
            "password": "wrongpassword"
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Invalid username or password" in res.data

    def test_login_success(self, client):
        res = client.post("/login", data={
            "username": "admin",
            "password": "admin123"
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Dashboard" in res.data

    def test_unauthenticated_redirect(self, client):
        res = client.get("/dashboard", follow_redirects=False)
        assert res.status_code == 302
        assert "/login" in res.headers["Location"]

    def test_login_rejects_protocol_relative_next_url(self, client):
        res = client.post("/login?next=//attacker.example", data={
            "username": "admin", "password": "admin123"
        }, follow_redirects=False)
        assert res.status_code == 302
        assert res.headers["Location"].endswith("/dashboard")

    def test_logout(self, auth_client):
        res = auth_client.get("/logout", follow_redirects=True)
        assert res.status_code == 200
        assert b"Login" in res.data or b"Username" in res.data


class TestAdminUserManagement:
    def _csrf(self, client):
        with client.session_transaction() as session:
            return session["user_management_csrf"]

    def test_admin_can_create_login_and_password_is_hashed(self, client):
        client.post("/login", data={"username": "admin", "password": "admin123"})
        page = client.get("/admin/users")
        assert page.status_code == 200
        assert b"Login &amp; Account Management" in page.data
        response = client.post("/admin/users/create", data={
            "csrf_token": self._csrf(client), "username": "newcashier",
            "full_name": "New Cashier", "role": "counter",
            "password": "TemporaryPass123", "customer_id": "", "supplier_id": "",
        })
        assert response.status_code == 302
        from database.db import get_connection
        from werkzeug.security import check_password_hash
        conn = get_connection()
        user = conn.execute("SELECT * FROM users WHERE username='newcashier'").fetchone()
        conn.close()
        assert user["role"] == "counter" and user["is_active"] == 1
        assert check_password_hash(user["password"], "TemporaryPass123")

    def test_seeded_admin_is_a_distinct_system_role(self):
        from database.db import get_connection
        conn = get_connection()
        role = conn.execute("SELECT role FROM users WHERE username='admin'").fetchone()[0]
        conn.close()
        assert role == "admin"

    def test_admin_cannot_disable_own_account(self, client):
        client.post("/login", data={"username": "admin", "password": "admin123"})
        client.get("/admin/users")
        from database.db import get_connection
        conn = get_connection()
        admin_id = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()[0]
        conn.close()
        response = client.post(f"/admin/users/{admin_id}/update", data={
            "csrf_token": self._csrf(client), "full_name": "System Administrator",
            "role": "admin", "is_active": "0",
        }, follow_redirects=True)
        assert b"cannot remove or disable your own administrator access" in response.data

    def test_password_reset_invalidates_existing_web_session(self, client):
        from database.db import get_connection
        from modules.user_accounts import create_user_account, reset_user_password

        ok, _, user_id = create_user_account("sessionuser", "Session User", "TemporaryPass123", "manager")
        assert ok
        conn = get_connection()
        user = dict(conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())
        conn.close()
        with client.session_transaction() as session:
            session["user"] = user

        ok, _ = reset_user_password(user_id, "ChangedTempPass123")
        assert ok
        response = client.get("/dashboard", follow_redirects=False)
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_manager_cannot_view_login_accounts(self, client):
        client.post("/login", data={"username": "manager", "password": "manager123"})
        response = client.get("/admin/users", follow_redirects=False)
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/dashboard")
        assert b"Login Accounts" not in client.get("/dashboard").data

    def test_admin_can_disable_an_account_and_login_is_blocked(self, client):
        client.post("/login", data={"username": "admin", "password": "admin123"})
        client.get("/admin/users")
        from database.db import get_connection
        conn = get_connection()
        target_id = conn.execute("SELECT id FROM users WHERE username='manager'").fetchone()[0]
        conn.close()
        response = client.post(f"/admin/users/{target_id}/update", data={
            "csrf_token": self._csrf(client), "full_name": "Floor Manager",
            "role": "manager", "is_active": "0",
        })
        assert response.status_code == 302
        client.get("/logout")
        login = client.post("/login", data={"username": "manager", "password": "manager123"}, follow_redirects=True)
        assert b"Invalid username or password" in login.data


class TestWebPages:
    def test_dashboard_renders(self, auth_client):
        res = auth_client.get("/dashboard")
        assert res.status_code == 200
        assert b"Dashboard" in res.data
        assert b"Today&#39;s Sales" in res.data or b"Today's Sales" in res.data

    def test_menu_page_and_crud(self, auth_client):
        # 1. View menu
        res = auth_client.get("/menu")
        assert res.status_code == 200
        assert b"Menu Management" in res.data

        # 2. Add dish
        res = auth_client.post("/menu/add", data={
            "name": "Web Test Biryani",
            "category": "Main Course",
            "price": "299.00",
            "available": "1"
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Web Test Biryani" in res.data

    def test_customers_page_and_add(self, auth_client):
        # 1. View customers
        res = auth_client.get("/customers")
        assert res.status_code == 200
        assert b"Customer Management" in res.data

        # 2. Add customer
        res = auth_client.post("/customers/add", data={
            "name": "Priya Sharma",
            "phone": "9876543210",
            "email": "priya@example.com"
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Priya Sharma" in res.data

    def test_orders_page_and_flow(self, auth_client):
        # 1. View orders
        res = auth_client.get("/orders")
        assert res.status_code == 200
        assert b"Order Management" in res.data

        # Add sample item
        ok, _ = add_menu_item("Paneer Tikka Special", "Starter", 220.0)
        assert ok
        matching = [it for it in get_all_menu_items() if it["name"] == "Paneer Tikka Special"]
        item_id = matching[0]["id"]
        ok, order_id = create_order()
        assert ok

        # Add to order
        res = auth_client.post(f"/orders/{order_id}/add-item", data={
            "menu_item_id": str(item_id),
            "quantity": "2",
            "unit_price": "0.01",
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Paneer Tikka Special" in res.data
        assert get_order_items(order_id)[0]["unit_price"] == 220.0

        other_ok, other_order_id = create_order()
        assert other_ok
        assert add_order_item(other_order_id, item_id, 1, 220.0)[0]
        other_item_id = get_order_items(other_order_id)[0]["id"]
        auth_client.post(f"/orders/{order_id}/remove-item/{other_item_id}", follow_redirects=True)
        assert len(get_order_items(other_order_id)) == 1

    def test_billing_and_history(self, auth_client):
        # Setup order with item
        ok, _ = add_menu_item("Butter Naan Fresh", "Bread", 40.0)
        assert ok
        matching = [it for it in get_all_menu_items() if it["name"] == "Butter Naan Fresh"]
        item_id = matching[0]["id"]
        ok, order_id = create_order()
        assert ok
        ok, _ = add_order_item(order_id, item_id, 3, 40.0)
        assert ok

        # View billing page for order
        res = auth_client.get(f"/billing/{order_id}")
        assert res.status_code == 200
        assert b"Subtotal" in res.data

        # Generate invoice
        res = auth_client.post(f"/billing/generate/{order_id}", follow_redirects=True)
        assert res.status_code == 200
        assert b"Invoice generated and saved successfully" in res.data

        # Billed orders are immutable; post-bill edits cannot change the invoice base.
        add_after_bill = auth_client.post(f"/orders/{order_id}/add-item", data={
            "menu_item_id": str(item_id), "quantity": "1", "unit_price": "0.01"
        }, follow_redirects=True)
        assert b"already been billed" in add_after_bill.data
        assert len(get_order_items(order_id)) == 1

        # Public post-bill feedback captures customer voice, once per billed order.
        res = auth_client.get(f"/feedback/{order_id}")
        assert res.status_code == 200
        assert b"How was your visit?" in res.data
        res = auth_client.post(f"/feedback/{order_id}", data={
            "overall_rating": "5",
            "order_accuracy": "4",
            "billing_accuracy": "5",
            "service_speed": "3",
            "issue_category": "None",
            "comment": "Everything was clear.",
        })
        assert res.status_code == 200
        assert b"Thank you for your feedback" in res.data
        res = auth_client.get(f"/feedback/{order_id}")
        assert b"Thank you for your feedback" in res.data

        # Printable invoice
        res = auth_client.get(f"/billing/print/{order_id}")
        assert res.status_code == 200
        assert b"SPICE GARDEN" in res.data
        assert b"Butter Naan" in res.data

        # Billing history page
        res = auth_client.get("/billing-history")
        assert res.status_code == 200
        assert b"Billing History" in res.data

    def test_settings_page(self, auth_client):
        res = auth_client.get("/settings")
        assert res.status_code == 200
        assert b"System Settings" in res.data

        res = auth_client.post("/settings/save", data={
            "restaurant_name": "Spice Garden Web",
            "tagline": "Good Food, Good Mood",
            "contact": "+91 9999999999",
            "email": "test@spicegarden.com",
            "gst_rate": "5.0",
            "gst_enabled": "1"
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"System settings updated successfully" in res.data

    def test_activity_logs_page(self, auth_client):
        res = auth_client.get("/activity")
        assert res.status_code == 200
        assert b"Activity Logs" in res.data

    def test_bug_tracker_page(self, auth_client):
        res = auth_client.get("/bugs")
        assert res.status_code == 200
        assert b"Defect Tracking" in res.data

        # Add bug
        res = auth_client.post("/bugs/add", data={
            "bug_id": "BUG999",
            "module": "Billing",
            "description": "Test defect reporting from web",
            "severity": "Medium",
            "status": "Open"
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"BUG999" in res.data

        # Closure is blocked until the corrective-action record is complete.
        res = auth_client.post("/bugs/update-status/BUG999", data={
            "status": "Fixed"
        }, follow_redirects=True)
        assert b"Record root cause, corrective action" in res.data

        # A defect needs a traceable cause, correction, prevention, and verification before closure.
        res = auth_client.post("/bugs/update-actions/BUG999", data={
            "impact": "Test flow",
            "owner": "Test owner",
            "root_cause": "Test root cause",
            "corrective_action": "Correct the defect",
            "preventive_action": "Add a regression guard",
            "verification_notes": "Verified in the test flow",
            "affected_version": "test",
        }, follow_redirects=True)
        assert res.status_code == 200

        # Update status after recording the action and its verification.
        res = auth_client.post("/bugs/update-status/BUG999", data={
            "status": "Fixed"
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Status for BUG999 updated" in res.data

    def test_quality_dashboard_page(self, auth_client):
        res = auth_client.get("/quality")
        assert res.status_code == 200
        assert b"Total Quality Management (TQM) Reports" in res.data
        assert b"Pareto 80/20" in res.data
        assert b"Fishbone" in res.data

    def test_error_logs_page(self, auth_client):
        res = auth_client.get("/logs")
        assert res.status_code == 200
        assert b"System Error Logs" in res.data


class TestStakeholderPortals:
    def _login(self, client, username, password):
        return client.post("/login", data={"username": username, "password": password}, follow_redirects=True)

    def test_customer_portal_order_flow_and_role_boundary(self, client):
        response = self._login(client, "customer", "customer123")
        assert response.status_code == 200
        assert b"My orders and feedback" in response.data

        available = [item for item in get_all_menu_items(available_only=True)]
        assert available, "Demo catalog should include an available item"
        item = available[0]
        response = client.post("/customer-portal", data={
            "menu_item_id": str(item["id"]), "quantity": "2"
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"sent to the restaurant team" in response.data
        assert item["name"].encode() in response.data

        # Customer access cannot expose internal dashboards or another customer's records.
        blocked = client.get("/quality", follow_redirects=False)
        assert blocked.status_code == 302
        assert "/customer-portal" in blocked.headers["Location"]

    def test_supplier_feedback_and_manager_review(self, client):
        response = self._login(client, "supplier", "supplier123")
        assert response.status_code == 200
        assert b"Voice and partnership feedback" in response.data
        response = client.post("/supplier-portal", data={
            "feedback_topic": "Delivery coordination",
            "partnership_rating": "4",
            "comment": "Receiving window was clear.",
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"Supplier feedback recorded" in response.data
        assert b"Receiving window was clear." in response.data

        blocked = client.get("/supplier-quality", follow_redirects=False)
        assert blocked.status_code == 302
        assert "/supplier-portal" in blocked.headers["Location"]

        client.get("/logout")
        self._login(client, "manager", "manager123")
        review = client.get("/supplier-quality")
        assert review.status_code == 200
        assert b"Supplier Quality" in review.data
        assert b"Fresh Farms Demo Supplier" in review.data
        missing = client.post("/supplier-quality/999/respond", data={
            "status": "Reviewing", "action_owner": "Manager", "response_note": "Review"
        }, follow_redirects=True)
        assert b"feedback record was not found" in missing.data
        developer_logs = client.get("/logs", follow_redirects=False)
        assert developer_logs.status_code == 302
        assert "/dashboard" in developer_logs.headers["Location"]

    def test_login_does_not_expose_demo_passwords_or_role_shortcuts(self, client):
        response = client.get("/login")
        assert b"Use the account credentials assigned to you" in response.data
        for credential in (b"dev123", b"owner123", b"manager123", b"customer123", b"supplier123", b"admin123"):
            assert credential not in response.data
        assert b"quickLogin" not in response.data
