"""MODULE 3: Admin complaint management and summary (Administrator)."""
from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)

from db import CATEGORIES, STATUSES, get_db
from modules.auth import role_required

bp = Blueprint("admin", __name__, url_prefix="/admin")

# BUSINESS RULE: status only moves forward, one step at a time.
# Pending -> In Progress -> Resolved. Resolved is final.
NEXT_STATUSES = {
    "Pending": ("In Progress",),
    "In Progress": ("Resolved",),
    "Resolved": (),
}


def find_complaint(complaint_id):
    complaint = get_db().execute(
        "SELECT c.*, u.full_name FROM complaints c JOIN users u ON u.id = c.student_id"
        " WHERE c.id = ?",
        (complaint_id,),
    ).fetchone()
    if complaint is None:
        abort(404, "Complaint not found.")
    return complaint


def detail_page(complaint_id):
    complaint = find_complaint(complaint_id)
    history = get_db().execute(
        "SELECT * FROM status_logs WHERE complaint_id = ? ORDER BY id", (complaint_id,)
    ).fetchall()
    return render_template("complaint_detail.html", complaint=complaint, history=history,
                           next_statuses=NEXT_STATUSES[complaint["status"]])


@bp.route("/complaints")
@role_required("admin")
def all_complaints():
    """List every complaint, optionally filtered by status and/or category."""
    status = request.args.get("status", "")
    category = request.args.get("category", "")

    sql = ("SELECT c.*, u.full_name FROM complaints c"
           " JOIN users u ON u.id = c.student_id WHERE 1 = 1")
    params = []
    # Unknown filter values are ignored. User input is only ever passed as a parameter.
    if status in STATUSES:
        sql += " AND c.status = ?"
        params.append(status)
    if category in CATEGORIES:
        sql += " AND c.category = ?"
        params.append(category)
    sql += " ORDER BY c.id DESC"

    rows = get_db().execute(sql, params).fetchall()
    return render_template("admin_list.html", complaints=rows, statuses=STATUSES,
                           categories=CATEGORIES, status=status, category=category)


@bp.route("/complaints/<int:complaint_id>")
@role_required("admin")
def view_complaint(complaint_id):
    return detail_page(complaint_id)


@bp.route("/complaints/<int:complaint_id>/status", methods=["POST"])
@role_required("admin")
def update_status(complaint_id):
    complaint = find_complaint(complaint_id)
    old_status = complaint["status"]
    new_status = request.form.get("new_status", "")
    remark = request.form.get("remark", "").replace("\r\n", "\n").strip()

    if new_status not in NEXT_STATUSES[old_status]:
        flash(f"Not allowed: cannot change status from '{old_status}' to '{new_status}'.",
              "error")
        return detail_page(complaint_id), 400
    if len(remark) > 500:
        flash("Remark must be 500 characters or fewer.", "error")
        return detail_page(complaint_id), 400

    db = get_db()
    with db:  # the update and its history row are saved together or not at all
        # "AND status = ?" protects against two admins updating at the same time.
        changed = db.execute(
            "UPDATE complaints SET status = ?, updated_at = datetime('now', 'localtime')"
            " WHERE id = ? AND status = ?",
            (new_status, complaint_id, old_status),
        ).rowcount
        if changed:
            db.execute(
                "INSERT INTO status_logs"
                " (complaint_id, changed_by, old_status, new_status, remark)"
                " VALUES (?, ?, ?, ?, ?)",
                (complaint_id, g.user["id"], old_status, new_status, remark),
            )
    if changed:
        flash(f"Status updated to '{new_status}'.", "success")
    else:
        flash("This complaint was changed by someone else. Please check it again.", "error")
    return redirect(url_for("admin.view_complaint", complaint_id=complaint_id))


@bp.route("/summary")
@role_required("admin")
def summary():
    """Count complaints for every category/status pair."""
    rows = get_db().execute(
        "SELECT category, status, COUNT(*) AS total FROM complaints"
        " GROUP BY category, status"
    ).fetchall()

    # Start every cell at zero so categories with no complaints are still listed.
    table = {c: {s: 0 for s in STATUSES} for c in CATEGORIES}
    for row in rows:
        table[row["category"]][row["status"]] = row["total"]
    by_status = {s: sum(table[c][s] for c in CATEGORIES) for s in STATUSES}

    return render_template("summary.html", table=table, by_status=by_status,
                           statuses=STATUSES, total=sum(by_status.values()))
