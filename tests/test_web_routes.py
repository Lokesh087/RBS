# tests/test_web_routes.py – Comprehensive Tests for Flask Web Application
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from modules.menu import add_menu_item, get_all_menu_items
from modules.customers import add_customer
from modules.orders import create_order, add_order_item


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
        "username": "manu",
        "password": "menu@1234"
    }, follow_redirects=True)
    assert response.status_code == 200
    return client


class TestAuthentication:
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

    def test_logout(self, auth_client):
        res = auth_client.get("/logout", follow_redirects=True)
        assert res.status_code == 200
        assert b"Login" in res.data or b"Username" in res.data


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
            "quantity": "2"
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Paneer Tikka Special" in res.data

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

        # Update status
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
