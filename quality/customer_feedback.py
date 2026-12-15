"""Customer voice data used by the TQM quality review."""

from database.db import get_connection

ISSUE_CATEGORIES = ("None", "Order accuracy", "Billing", "Service speed", "Other")


def submit_feedback(order_id, overall, order_accuracy, billing_accuracy,
                    service_speed, issue_category="None", comment=""):
    """Save one validated feedback response for a billed order."""
    try:
        ratings = [int(value) for value in
                   (overall, order_accuracy, billing_accuracy, service_speed)]
    except (TypeError, ValueError):
        return False, "Please provide a rating from 1 to 5 for each question."
    if any(value < 1 or value > 5 for value in ratings):
        return False, "Ratings must be between 1 and 5."
    if issue_category not in ISSUE_CATEGORIES:
        return False, "Please choose a valid feedback category."
    comment = (comment or "").strip()
    if len(comment) > 1000:
        return False, "Comments must be 1,000 characters or fewer."

    conn = get_connection()
    try:
        if not conn.execute("SELECT 1 FROM bills WHERE order_id=?", (order_id,)).fetchone():
            return False, "Feedback is available only for a completed bill."
        conn.execute(
            """INSERT INTO customer_feedback
               (order_id, overall_rating, order_accuracy, billing_accuracy,
                service_speed, issue_category, comment)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (order_id, *ratings, issue_category, comment),
        )
        conn.commit()
        return True, "Thank you. Your feedback has been recorded."
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            return False, "Feedback for this order has already been submitted."
        raise
    finally:
        conn.close()


def feedback_summary():
    """Return observed feedback measures and their sample size."""
    conn = get_connection()
    try:
        row = conn.execute(
            """SELECT COUNT(*) AS responses,
                      ROUND(AVG(overall_rating), 2) AS average_rating,
                      SUM(CASE WHEN overall_rating <= 2 THEN 1 ELSE 0 END) AS low_ratings,
                      SUM(CASE WHEN issue_category != 'None' THEN 1 ELSE 0 END) AS issue_reports
               FROM customer_feedback"""
        ).fetchone()
        bills = conn.execute("SELECT COUNT(*) FROM bills").fetchone()[0]
        data = dict(row)
        data["billed_orders"] = bills
        data["response_rate"] = round(data["responses"] * 100 / bills, 1) if bills else None
        data["issue_rate"] = round(data["issue_reports"] * 100 / data["responses"], 1) if data["responses"] else None
        return data
    finally:
        conn.close()
