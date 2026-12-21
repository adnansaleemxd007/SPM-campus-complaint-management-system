# Campus Complaint and Maintenance Management System

Python 3 + Flask + SQLite. Server-rendered pages, one small local script (static/app.js, auto-applies filters), no external services.

## Setup

Needs Python 3.9 or newer. Run these inside this folder.

    python -m venv .venv
    .venv\Scripts\activate            # Windows (PowerShell or cmd)
    source .venv/bin/activate         # macOS / Linux
    pip install -r requirements.txt
    python seed.py                    # creates campus.db with sample data
    python app.py                     # open http://127.0.0.1:5000

On macOS/Linux use `python3` if `python` is not found.
`pip install` needs internet once. After that the application runs fully offline.

| Demo account | Password   | Role    |
|--------------|------------|---------|
| admin        | admin123   | Administrator |
| ali          | student123 | Student |
| sara         | student123 | Student |

To test both roles at once, use a normal window and a private window.

## Database: reset, export, restore

    python seed.py --reset     # stop the app first; wipes and re-seeds
    python export_db.py        # writes exports/campus_export.sql (schema + data)

Restore an export into a new file (restored.db must not already exist):

    python -c "import sqlite3; sqlite3.connect('restored.db').executescript(open('exports/campus_export.sql', encoding='utf-8').read())"

## Files

| Path | Purpose |
|---|---|
| app.py | Starts the app, registers modules, CSRF check, error pages |
| db.py | Database connection, category and status lists |
| schema.sql | The 3 table definitions |
| seed.py / export_db.py | Sample data / SQL export |
| modules/auth.py | Module 1: authentication and role access |
| modules/complaints.py | Module 2: student submission and tracking |
| modules/admin.py | Module 3: admin management and summary |
| templates/, static/ | HTML pages and one stylesheet |
| tests/test_app.py | Automated tests |
| docs/ | Architecture and constraints, test plan, walkthrough |
| CHANGELOG.md | 3-day progress log |

## Scope

Core: login with 2 roles, submit complaint, view own complaints, admin list and filter,
status update, summary.

Additional features (1 of the 2 allowed):
1. **Status history with admin remarks**, visible to the student and the administrator
   (table `status_logs`).

Deliberately left out: registration, password change, editing or deleting complaints,
file uploads, email or notifications.

## Known limits

This is a local demonstration, not a production deployment: it uses Flask's development
server, the demo passwords are public, there is no login rate limit, and restarting the
server logs everyone out.
