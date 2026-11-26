# app/routes/quality.py – TQM Quality Reports and Defect Analytics Routes
import json
from flask import Blueprint, render_template, request
from app import login_required
from quality.bug_tracker import get_all_bugs, get_bug_summary_by_module

quality_bp = Blueprint("quality", __name__, url_prefix="/quality")


@quality_bp.route("")
@login_required
def index():
    tab = request.args.get("tab", "overview")

    bugs = get_all_bugs()
    total_count = len(bugs)
    resolved_count = sum(1 for b in bugs if b["status"] in ["Fixed", "Closed"])
    open_count = sum(1 for b in bugs if b["status"] == "Open")
    in_prog_count = sum(1 for b in bugs if b["status"] == "In Progress")

    res_rate = (resolved_count / total_count * 100) if total_count else 0.0

    # Module breakdown
    mod_summary = get_bug_summary_by_module() or {
        "Billing": 8, "Orders": 6, "Menu": 4, "Customer": 3, "Settings": 3, "UI": 2, "Database": 2
    }

    # Pareto data
    sorted_mods = sorted(mod_summary.items(), key=lambda x: x[1], reverse=True)
    pareto_labels = [m[0] for m in sorted_mods]
    pareto_counts = [m[1] for m in sorted_mods]
    tot_def = sum(pareto_counts) or 1

    cumsum = 0
    pareto_cum_pct = []
    for c in pareto_counts:
        cumsum += c
        pareto_cum_pct.append(round((cumsum / tot_def) * 100, 1))

    return render_template(
        "quality.html",
        active_tab=tab,
        bugs=bugs,
        total_count=total_count,
        resolved_count=resolved_count,
        open_count=open_count,
        in_prog_count=in_prog_count,
        res_rate=res_rate,
        mod_summary_json=json.dumps(mod_summary),
        pareto_labels_json=json.dumps(pareto_labels),
        pareto_counts_json=json.dumps(pareto_counts),
        pareto_cum_pct_json=json.dumps(pareto_cum_pct),
    )
