# modules/orders.py  – Order Management
from database.db import get_connection
from quality.validator import validate_order_item, ValidationError
from quality.error_logger import log_error, log_info

ORDER_NOT_EDITABLE = "Order was not found, is no longer open, or has already been billed."


def _get_editable_order(conn, order_id):
    return conn.execute(
        """SELECT o.id FROM orders o LEFT JOIN bills b ON b.order_id=o.id
           WHERE o.id=? AND o.status='open' AND b.id IS NULL""",
        (order_id,),
    ).fetchone()


def create_order(customer_id=None) -> tuple[bool, str | int]:
    """Create an empty order shell and return its ID."""
    try:
        conn = get_connection()
        cur = conn.execute(
            "INSERT INTO orders (customer_id, status) VALUES (?, 'open')", (customer_id,)
        )
        order_id = cur.lastrowid
        conn.commit()
        conn.close()
        log_info("Order", f"Created order id={order_id}")
        return True, order_id
    except Exception as e:
        log_error("Order", "Failed to create order", str(e))
        return False, "⚠️ Unable to create order."


def add_order_item(order_id: int, menu_item_id: int, quantity, unit_price: float | None = None) -> tuple[bool, str]:
    """Add an item using the current server-side menu price.

    `unit_price` remains accepted for older callers but is deliberately ignored.
    """
    try:
        data = validate_order_item(menu_item_id, quantity)
    except ValidationError as ve:
        return False, str(ve)
    try:
        conn = get_connection()
        if not _get_editable_order(conn, order_id):
            conn.close()
            return False, ORDER_NOT_EDITABLE
        menu_item = conn.execute(
            "SELECT price, available FROM menu_items WHERE id=?", (data["menu_item_id"],)
        ).fetchone()
        if not menu_item or not menu_item["available"]:
            conn.close()
            return False, "Selected menu item is not available."
        authoritative_price = float(menu_item["price"])
        # Check if item already exists in order — update quantity instead
        existing = conn.execute(
            "SELECT id, quantity FROM order_items WHERE order_id=? AND menu_item_id=?",
            (order_id, data["menu_item_id"]),
        ).fetchone()
        if existing:
            new_qty = existing["quantity"] + data["quantity"]
            conn.execute(
                "UPDATE order_items SET quantity=? WHERE id=?",
                (new_qty, existing["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (?,?,?,?)",
                (order_id, data["menu_item_id"], data["quantity"], authoritative_price),
            )
        conn.commit()
        conn.close()
        return True, "✅ Item added to order."
    except Exception as e:
        log_error("Order", "Failed to add order item", str(e))
        return False, "⚠️ Unable to add item."


def remove_order_item(order_item_id: int, order_id: int | None = None) -> tuple[bool, str]:
    try:
        conn = get_connection()
        params = [order_item_id]
        order_filter = ""
        if order_id is not None:
            order_filter = " AND oi.order_id=?"
            params.append(order_id)
        item = conn.execute(
            """SELECT oi.id, oi.order_id FROM order_items oi
               JOIN orders o ON o.id=oi.order_id LEFT JOIN bills b ON b.order_id=o.id
               WHERE oi.id=? AND o.status='open' AND b.id IS NULL""" + order_filter,
            params,
        ).fetchone()
        if not item:
            conn.close()
            return False, ORDER_NOT_EDITABLE
        conn.execute("DELETE FROM order_items WHERE id=? AND order_id=?", (order_item_id, item["order_id"]))
        conn.commit()
        conn.close()
        return True, "✅ Item removed."
    except Exception as e:
        log_error("Order", "Failed to remove order item", str(e))
        return False, "⚠️ Unable to remove item."


def decrement_order_item(order_id: int, order_item_id: int) -> tuple[bool, str]:
    """Decrease an item only when it belongs to an open, unbilled order."""
    try:
        conn = get_connection()
        if not _get_editable_order(conn, order_id):
            conn.close()
            return False, ORDER_NOT_EDITABLE
        row = conn.execute(
            "SELECT quantity FROM order_items WHERE id=? AND order_id=?",
            (order_item_id, order_id),
        ).fetchone()
        if not row:
            conn.close()
            return False, "Order item was not found in this order."
        if row["quantity"] > 1:
            conn.execute("UPDATE order_items SET quantity=quantity-1 WHERE id=? AND order_id=?", (order_item_id, order_id))
        else:
            conn.execute("DELETE FROM order_items WHERE id=? AND order_id=?", (order_item_id, order_id))
        conn.commit()
        conn.close()
        return True, "Order quantity updated."
    except Exception as e:
        log_error("Order", "Failed to decrement order item", str(e))
        return False, "⚠️ Unable to update order quantity."


def clear_order_items(order_id: int) -> tuple[bool, str]:
    """Clear an order only while it is open and has not been billed."""
    try:
        conn = get_connection()
        if not _get_editable_order(conn, order_id):
            conn.close()
            return False, ORDER_NOT_EDITABLE
        conn.execute("DELETE FROM order_items WHERE order_id=?", (order_id,))
        conn.commit()
        conn.close()
        return True, "Order items cleared."
    except Exception as e:
        log_error("Order", "Failed to clear order items", str(e))
        return False, "⚠️ Unable to clear order items."


def get_order_items(order_id: int) -> list[dict]:
    """Return all items for an order with menu item details."""
    try:
        conn = get_connection()
        rows = conn.execute(
            """SELECT oi.id, oi.menu_item_id, m.name, oi.quantity, oi.unit_price,
                      (oi.quantity * oi.unit_price) AS line_total
               FROM order_items oi
               JOIN menu_items m ON m.id = oi.menu_item_id
               WHERE oi.order_id = ?""",
            (order_id,),
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception as e:
        log_error("Order", "Failed to fetch order items", str(e))
        return []


def get_all_orders() -> list[dict]:
    """Return all orders with customer name and bill total."""
    try:
        conn = get_connection()
        rows = conn.execute(
            """SELECT o.id, o.status, o.created_at,
                      COALESCE(c.name, 'Walk-in') AS customer_name,
                      COALESCE(b.total, 0) AS total
               FROM orders o
               LEFT JOIN customers c ON c.id = o.customer_id
               LEFT JOIN bills b ON b.order_id = o.id
               ORDER BY o.created_at DESC"""
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception as e:
        log_error("Order", "Failed to fetch orders", str(e))
        return []


def close_order(order_id: int) -> tuple[bool, str]:
    """Mark order as 'closed' after billing."""
    try:
        conn = get_connection()
        conn.execute("UPDATE orders SET status='closed' WHERE id=?", (order_id,))
        conn.commit()
        conn.close()
        return True, "Order closed."
    except Exception as e:
        log_error("Order", "Failed to close order", str(e))
        return False, "⚠️ Unable to close order."


def delete_order(order_id: int) -> tuple[bool, str]:
    """Delete an open order and its items."""
    try:
        conn = get_connection()
        if not _get_editable_order(conn, order_id):
            conn.close()
            return False, ORDER_NOT_EDITABLE
        conn.execute("DELETE FROM order_items WHERE order_id=?", (order_id,))
        conn.execute("DELETE FROM orders WHERE id=?", (order_id,))
        conn.commit()
        conn.close()
        return True, "✅ Order deleted."
    except Exception as e:
        log_error("Order", "Failed to delete order", str(e))
        return False, "⚠️ Unable to delete order."
