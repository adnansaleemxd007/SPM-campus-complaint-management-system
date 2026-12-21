"""Shared database helpers (support code, not a functional module)."""
import sqlite3
from pathlib import Path

from flask import current_app, g

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB = BASE_DIR / "campus.db"
SCHEMA_FILE = BASE_DIR / "schema.sql"

# Business constants. They must match the CHECK constraints in schema.sql.
CATEGORIES = ("Classroom", "Laboratory", "Furniture", "Electricity", "Internet", "Other")
STATUSES = ("Pending", "In Progress", "Resolved")


def connect(path):
    """Open a SQLite connection with named columns and foreign keys enforced."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    """Return one connection per web request."""
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()
