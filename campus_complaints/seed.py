"""Create the database and load sample data.

    python seed.py            create campus.db (refuses to overwrite)
    python seed.py --reset    delete campus.db and create it again
"""
import sys
from pathlib import Path

from werkzeug.security import generate_password_hash

from db import DEFAULT_DB, SCHEMA_FILE, connect

# (username, password, full name, role) - demo accounts only.
USERS = [
    ("admin", "admin123", "Campus Administrator", "admin"),
    ("ali", "student123", "Ali Khan", "student"),
    ("sara", "student123", "Sara Ahmed", "student"),
]

# (student username, category, location, title, description, final status)
COMPLAINTS = [
    ("ali", "Classroom", "Block A, Room 12", "Projector not working",
     "The projector does not turn on during lectures.", "Pending"),
    ("ali", "Internet", "Library, 2nd floor", "Wi-Fi keeps disconnecting",
     "The connection drops every few minutes.", "In Progress"),
    ("sara", "Furniture", "Block B, Room 4", "Broken chairs",
     "Three chairs have broken back rests.", "Resolved"),
    ("sara", "Electricity", "Computer Lab 1", "Faulty power socket",
     "The socket near workstation 7 sparks when used.", "Pending"),
]

# Status steps needed to reach each final status.
PATHS = {
    "Pending": [],
    "In Progress": [("Pending", "In Progress", "Technician assigned.")],
    "Resolved": [("Pending", "In Progress", "Technician assigned."),
                 ("In Progress", "Resolved", "Work completed.")],
}


def seed(db_path):
    """Build a fresh database at db_path (the file must not already exist)."""
    conn = connect(db_path)
    with conn:
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        ids = {}
        for username, password, full_name, role in USERS:
            cur = conn.execute(
                "INSERT INTO users (username, password_hash, full_name, role)"
                " VALUES (?, ?, ?, ?)",
                (username, generate_password_hash(password, method="pbkdf2:sha256"),
                 full_name, role),
            )
            ids[username] = cur.lastrowid

        for student, category, location, title, description, status in COMPLAINTS:
            cur = conn.execute(
                "INSERT INTO complaints"
                " (student_id, category, location, title, description, status)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (ids[student], category, location, title, description, status),
            )
            for old, new, remark in PATHS[status]:
                conn.execute(
                    "INSERT INTO status_logs"
                    " (complaint_id, changed_by, old_status, new_status, remark)"
                    " VALUES (?, ?, ?, ?, ?)",
                    (cur.lastrowid, ids["admin"], old, new, remark),
                )
    conn.close()


if __name__ == "__main__":
    path = Path(DEFAULT_DB)
    if path.exists():
        if "--reset" not in sys.argv:
            sys.exit("campus.db already exists. Run 'python seed.py --reset' to recreate it.")
        path.unlink()
    seed(path)
    print(f"Database created: {path}")
