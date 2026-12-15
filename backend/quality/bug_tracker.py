# quality/bug_tracker.py
# Q09 Feature 4 – Bug Tracker
# CRUD interface for the bug_tracker table used in TQM analysis.

from database.db import get_connection
from quality.error_logger import log_error
from datetime import datetime


def add_bug(bug_id: str, module: str, description: str, severity: str,
            status: str = "Open", reporter: str = ""):
    """Insert a new bug record."""
    try:
        conn = get_connection()
        conn.execute(
            """INSERT INTO bug_tracker (bug_id, module, description, severity, status)
               VALUES (?, ?, ?, ?, ?)""",
            (bug_id, module, description, severity, status),
        )
        conn.execute(
            "INSERT INTO bug_status_history (bug_id, old_status, new_status, changed_by, note) VALUES (?, NULL, ?, ?, ?)",
            (bug_id, status, reporter, "Defect reported"),
        )
        if reporter:
            conn.execute("UPDATE bug_tracker SET reporter=? WHERE bug_id=?", (reporter, bug_id))
        conn.commit()
        conn.close()
        return True, "Bug added successfully."
    except Exception as e:
        log_error("BugTracker", "Failed to add bug", str(e))
        return False, f"Error: {e}"


def get_all_bugs(include_samples: bool = False):
    """Return all bugs as a list of dicts."""
    try:
        conn = get_connection()
        sql = "SELECT * FROM bug_tracker"
        if not include_samples:
            sql += " WHERE is_sample=0"
        rows = conn.execute(sql + " ORDER BY reported_at DESC").fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception as e:
        log_error("BugTracker", "Failed to fetch bugs", str(e))
        return []


def update_bug_status(bug_id: str, new_status: str, changed_by: str = ""):
    """Update status with audit history; require a verified CAPA before closure."""
    try:
        conn = get_connection()
        row = conn.execute("SELECT * FROM bug_tracker WHERE bug_id=?", (bug_id,)).fetchone()
        if not row:
            conn.close()
            return False, "Defect was not found."
        if row["is_sample"]:
            conn.close()
            return False, "Demo records are read-only. Report a new defect to track project work."
        if new_status not in ("Open", "In Progress", "Fixed", "Closed"):
            conn.close()
            return False, "Invalid defect status."
        if new_status in ("Fixed", "Closed"):
            required = ("root_cause", "corrective_action", "preventive_action", "verification_notes")
            if any(not row[field].strip() for field in required):
                conn.close()
                return False, "Record root cause, corrective action, prevention, and verification before marking fixed or closed."
        resolved_at = datetime.now().isoformat(timespec="seconds") if new_status in ("Fixed", "Closed") else None
        conn.execute(
            "UPDATE bug_tracker SET status=?, resolved_at=? WHERE bug_id=?",
            (new_status, resolved_at, bug_id),
        )
        if row["status"] != new_status:
            conn.execute(
                "INSERT INTO bug_status_history (bug_id, old_status, new_status, changed_by) VALUES (?, ?, ?, ?)",
                (bug_id, row["status"], new_status, changed_by),
            )
        conn.commit()
        conn.close()
        return True, "Status updated."
    except Exception as e:
        log_error("BugTracker", "Failed to update bug", str(e))
        return False, str(e)


def update_bug_actions(bug_id: str, impact: str, owner: str, root_cause: str,
                       corrective_action: str, preventive_action: str,
                       verification_notes: str, affected_version: str,
                       changed_by: str = ""):
    """Save the defect's impact and corrective/preventive action record."""
    values = [impact, owner, root_cause, corrective_action, preventive_action,
              verification_notes, affected_version]
    values = [str(value or "").strip() for value in values]
    if any(len(value) > 2000 for value in values):
        return False, "Each action field must be 2,000 characters or fewer."
    try:
        conn = get_connection()
        current = conn.execute("SELECT status, is_sample FROM bug_tracker WHERE bug_id=?", (bug_id,)).fetchone()
        if not current:
            conn.close()
            return False, "Defect was not found."
        if current["is_sample"]:
            conn.close()
            return False, "Demo records are read-only."
        if current["status"] in ("Fixed", "Closed") and any(not values[index] for index in (2, 3, 4, 5)):
            conn.close()
            return False, "A fixed or closed defect must retain root cause, correction, prevention, and verification."
        cur = conn.execute(
            """UPDATE bug_tracker SET impact=?, owner=?, root_cause=?, corrective_action=?,
               preventive_action=?, verification_notes=?, affected_version=? WHERE bug_id=?""",
            (*values, bug_id),
        )
        conn.execute(
            "INSERT INTO bug_status_history (bug_id, old_status, new_status, changed_by, note) VALUES (?, ?, ?, ?, ?)",
            (bug_id, current["status"], current["status"], changed_by, "Corrective-action record updated"),
        )
        conn.commit()
        conn.close()
        return (True, "Corrective-action record saved.") if cur.rowcount else (False, "Defect was not found.")
    except Exception as e:
        log_error("BugTracker", "Failed to save corrective action", str(e))
        return False, "Unable to save the corrective-action record."


def delete_bug(bug_id: str):
    """Keep defect records as quality evidence; use Closed instead of deletion."""
    return False, "Defect records are retained for quality analysis. Set the status to Closed instead."


def get_bug_summary_by_module(include_samples: bool = False):
    """Return a dict of {module: count} for Pareto analysis."""
    try:
        conn = get_connection()
        sql = "SELECT module, COUNT(*) as cnt FROM bug_tracker"
        if not include_samples:
            sql += " WHERE is_sample=0"
        rows = conn.execute(sql + " GROUP BY module ORDER BY cnt DESC").fetchall()
        conn.close()
        return {r["module"]: r["cnt"] for r in rows}
    except Exception as e:
        log_error("BugTracker", "Failed to get summary", str(e))
        return {}


def get_bug_history(bug_id: str):
    """Return the append-only status and action audit trail for a defect."""
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM bug_status_history WHERE bug_id=? ORDER BY changed_at DESC, id DESC",
            (bug_id,),
        ).fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except Exception as e:
        log_error("BugTracker", "Failed to fetch defect history", str(e))
        return []
