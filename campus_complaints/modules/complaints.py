"""MODULE 2: Complaint submission and tracking (Student).

Students create complaints and see only their own.
"""
from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)

from db import CATEGORIES, get_db
from modules.auth import role_required

bp = Blueprint("complaints", __name__, url_prefix="/student")

# Field name -> (label, maximum length). Matches the limits in schema.sql.
TEXT_FIELDS = {
    "location": ("Location", 100),
    "title": ("Title", 100),
    "description": ("Description", 1000),
}


def validate(form):
    """Return (cleaned_values, list_of_error_messages)."""
    errors = []
    values = {"category": form.get("category", "")}
    if values["category"] not in CATEGORIES:
        errors.append("Choose a valid category.")
    for name, (label, limit) in TEXT_FIELDS.items():
        # Browsers send new lines as \r\n; count each one as a single character.
        values[name] = form.get(name, "").replace("\r\n", "\n").strip()
        if not values[name]:
            errors.append(f"{label} is required.")
        elif len(values[name]) > limit:
            errors.append(f"{label} must be {limit} characters or fewer.")
    return values, errors


@bp.route("/complaints")
@role_required("student")
def my_complaints():
    rows = get_db().execute(
        "SELECT * FROM complaints WHERE student_id = ? ORDER BY id DESC", (g.user["id"],)
    ).fetchall()
    return render_template("student_list.html", complaints=rows)


@bp.route("/complaints/new", methods=["GET", "POST"])
@role_required("student")
def new_complaint():
    values, errors = {}, []
    if request.method == "POST":
        values, errors = validate(request.form)
        if not errors:
            db = get_db()
            with db:  # commits on success, rolls back on error
                # student_id comes from the session, never from the form.
                # status is not set here, so the database default 'Pending' applies.
                db.execute(
                    "INSERT INTO complaints"
                    " (student_id, category, location, title, description)"
                    " VALUES (?, ?, ?, ?, ?)",
                    (g.user["id"], values["category"], values["location"],
                     values["title"], values["description"]),
                )
            flash("Complaint submitted.", "success")
            return redirect(url_for("complaints.my_complaints"))
    page = render_template("complaint_new.html", categories=CATEGORIES,
                           values=values, errors=errors)
    return page, 400 if errors else 200


@bp.route("/complaints/<int:complaint_id>")
@role_required("student")
def view_complaint(complaint_id):
    db = get_db()
    # Filtering by student_id stops one student reading another's complaint.
    complaint = db.execute(
        "SELECT c.*, u.full_name FROM complaints c JOIN users u ON u.id = c.student_id"
        " WHERE c.id = ? AND c.student_id = ?",
        (complaint_id, g.user["id"]),
    ).fetchone()
    if complaint is None:
        abort(404, "Complaint not found.")
    history = db.execute(
        "SELECT * FROM status_logs WHERE complaint_id = ? ORDER BY id", (complaint_id,)
    ).fetchall()
    return render_template("complaint_detail.html", complaint=complaint,
                           history=history, next_statuses=[])
