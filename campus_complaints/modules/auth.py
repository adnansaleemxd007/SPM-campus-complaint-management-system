"""MODULE 1: Authentication and role access.

Handles login, logout and the role_required() guard used by the other modules.
"""
from functools import wraps

from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash

from db import get_db

bp = Blueprint("auth", __name__)

# Landing page for each of the two roles.
HOME_PAGES = {"student": "complaints.my_complaints", "admin": "admin.all_complaints"}


@bp.before_app_request
def load_user():
    """Look up the logged-in user before every request."""
    g.user = None
    user_id = session.get("user_id")
    if user_id is not None:
        g.user = get_db().execute(
            "SELECT id, username, full_name, role FROM users WHERE id = ?", (user_id,)
        ).fetchone()


def role_required(role):
    """Allow a page only for one role. Anonymous visitors go to the login page."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                return redirect(url_for("auth.login"))
            if g.user["role"] != role:
                abort(403, "Your account is not allowed to open this page.")
            return view(*args, **kwargs)
        return wrapped
    return decorator


@bp.route("/home")
def home():
    if g.user is None:
        return redirect(url_for("auth.login"))
    return redirect(url_for(HOME_PAGES[g.user["role"]]))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT id, password_hash FROM users WHERE username = ?", (username,)
        ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("auth.home"))
        # Same message for a wrong username or password.
        flash("Invalid username or password.", "error")
        return render_template("login.html", username=username), 401
    return render_template("login.html", username="")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
