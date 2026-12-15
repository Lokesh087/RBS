from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from app import login_required, roles_required
from database.db import get_connection
from quality.validator import ValidationError, require_positive_int

supplier_portal_bp = Blueprint("supplier_portal", __name__)
SUPPLIER_TOPICS = ("Order information", "Delivery coordination", "Receiving process", "Payment communication", "Other")


@supplier_portal_bp.route("/supplier-portal", methods=["GET", "POST"])
@login_required
@roles_required("supplier")
def index():
    supplier_id = session["user"].get("supplier_id")
    if not supplier_id:
        abort(403)
    if request.method == "POST":
        topic = request.form.get("feedback_topic", "")
        comment = request.form.get("comment", "").strip()
        try:
            rating = require_positive_int(request.form.get("partnership_rating"), "Rating")
            if rating > 5:
                raise ValidationError("Rating must be between 1 and 5.")
            if topic not in SUPPLIER_TOPICS:
                raise ValidationError("Choose a valid feedback topic.")
            if not comment:
                raise ValidationError("Please add a short note so the improvement team can understand your feedback.")
            if len(comment) > 1000:
                raise ValidationError("Comments must be 1,000 characters or fewer.")
        except ValidationError as exc:
            flash(str(exc), "danger")
            return redirect(url_for("supplier_portal.index"))

        conn = get_connection()
        try:
            conn.execute(
                """INSERT INTO supplier_feedback
                   (supplier_id, feedback_topic, partnership_rating, comment)
                   VALUES (?, ?, ?, ?)""",
                (supplier_id, topic, rating, comment),
            )
            conn.commit()
        finally:
            conn.close()
        flash("Supplier feedback recorded for the improvement review.", "success")
        return redirect(url_for("supplier_portal.index"))

    conn = get_connection()
    try:
        supplier = conn.execute("SELECT * FROM suppliers WHERE id=?", (supplier_id,)).fetchone()
        reports = conn.execute(
            "SELECT * FROM supplier_feedback WHERE supplier_id=? ORDER BY submitted_at DESC LIMIT 50",
            (supplier_id,),
        ).fetchall()
    finally:
        conn.close()
    if not supplier:
        abort(404)
    return render_template("supplier_portal.html", supplier=dict(supplier), reports=[dict(row) for row in reports], topics=SUPPLIER_TOPICS)


@supplier_portal_bp.route("/supplier-quality")
@login_required
@roles_required("developer", "owner", "manager")
def review():
    conn = get_connection()
    try:
        summary = conn.execute(
            """SELECT COUNT(*) AS reports, ROUND(AVG(partnership_rating), 2) AS avg_rating,
                      SUM(CASE WHEN partnership_rating <= 2 THEN 1 ELSE 0 END) AS low_ratings
               FROM supplier_feedback"""
        ).fetchone()
        rows = conn.execute(
            """SELECT r.*, s.supplier_name FROM supplier_feedback r
               JOIN suppliers s ON s.id=r.supplier_id ORDER BY r.submitted_at DESC LIMIT 100"""
        ).fetchall()
        by_supplier = conn.execute(
            """SELECT s.supplier_name, COUNT(f.id) AS responses,
                      ROUND(AVG(f.partnership_rating), 2) AS avg_rating
               FROM suppliers s LEFT JOIN supplier_feedback f ON f.supplier_id=s.id
               GROUP BY s.id ORDER BY responses DESC, s.supplier_name"""
        ).fetchall()
    finally:
        conn.close()
    return render_template("supplier_quality_review.html", summary=dict(summary), reports=[dict(row) for row in rows], supplier_summary=[dict(row) for row in by_supplier])


@supplier_portal_bp.route("/supplier-quality/<int:feedback_id>/respond", methods=["POST"])
@login_required
@roles_required("developer", "owner", "manager")
def respond(feedback_id):
    status = request.form.get("status", "Reviewing")
    owner = request.form.get("action_owner", "").strip()
    response = request.form.get("response_note", "").strip()
    if status not in ("New", "Reviewing", "Action agreed", "Closed"):
        flash("Choose a valid follow-up status.", "danger")
        return redirect(url_for("supplier_portal.review"))
    if len(owner) > 120 or len(response) > 2000:
        flash("Owner or response note is too long.", "danger")
        return redirect(url_for("supplier_portal.review"))
    conn = get_connection()
    try:
        cursor = conn.execute(
            """UPDATE supplier_feedback SET status=?, action_owner=?, response_note=?, reviewed_at=CURRENT_TIMESTAMP
               WHERE id=?""",
            (status, owner, response, feedback_id),
        )
        conn.commit()
    finally:
        conn.close()
    if cursor.rowcount == 0:
        flash("Supplier feedback record was not found.", "danger")
    else:
        flash("Supplier feedback follow-up saved.", "success")
    return redirect(url_for("supplier_portal.review"))
