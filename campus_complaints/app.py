"""Application entry point. Run with: python app.py

The three functional modules live in the modules/ folder:
  Module 1  modules/auth.py        Authentication and role access
  Module 2  modules/complaints.py  Student complaint submission and tracking
  Module 3  modules/admin.py       Admin complaint management and summary
"""
import secrets

from flask import Flask, abort, redirect, render_template, request, session, url_for

from db import DEFAULT_DB, close_db
from modules import admin, auth, complaints


def create_app(database=DEFAULT_DB):
    app = Flask(__name__)
    app.config.update(
        DATABASE=str(database),
        # New key on every start, so restarting the server logs everyone out.
        SECRET_KEY=secrets.token_hex(32),
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    app.teardown_appcontext(close_db)
    app.register_blueprint(auth.bp)
    app.register_blueprint(complaints.bp)
    app.register_blueprint(admin.bp)

    @app.before_request
    def check_csrf():
        """Reject any form post that did not come from our own pages."""
        if request.method == "POST":
            expected = session.get("csrf_token")
            sent = request.form.get("csrf_token", "")
            if not expected or not secrets.compare_digest(expected.encode(), sent.encode()):
                abort(400, "Your form expired. Go back, reload the page and try again.")

    @app.context_processor
    def inject_csrf():
        def csrf_token():
            if "csrf_token" not in session:
                session["csrf_token"] = secrets.token_hex(16)
            return session["csrf_token"]
        return {"csrf_token": csrf_token}

    @app.route("/")
    def index():
        return redirect(url_for("auth.home"))

    def show_error(error):
        return render_template("error.html", error=error), error.code

    for code in (400, 403, 404):
        app.register_error_handler(code, show_error)

    return app


if __name__ == "__main__":
    if not DEFAULT_DB.exists():
        raise SystemExit("No database found. Run 'python seed.py' first.")
    create_app().run(host="127.0.0.1", port=5000)
