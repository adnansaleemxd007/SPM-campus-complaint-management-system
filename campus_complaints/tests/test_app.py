"""Automated tests. Run from the project folder: python -m unittest -v

Each test uses its own temporary database, so campus.db is never touched.
"""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app
from export_db import export
from seed import seed


class ComplaintSystemTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        seed(self.db_path)
        app = create_app(self.db_path)
        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    # ---- helpers -------------------------------------------------------
    def post(self, url, data=None):
        """POST a form the way a browser does, including the CSRF token."""
        with self.client.session_transaction() as session:
            token = session.setdefault("csrf_token", "test-token")
        return self.client.post(url, data={**(data or {}), "csrf_token": token})

    def login(self, username, password):
        return self.post("/login", {"username": username, "password": password})

    def query(self, sql, params=()):
        conn = sqlite3.connect(self.db_path)
        rows = conn.execute(sql, params).fetchall()
        conn.close()
        return rows

    def status_of(self, complaint_id):
        return self.query("SELECT status FROM complaints WHERE id = ?", (complaint_id,))[0][0]

    # ---- positive tests ------------------------------------------------
    def test_tc1_student_submits_and_tracks_complaint(self):
        self.login("ali", "student123")
        response = self.post("/student/complaints/new", {
            "category": "Laboratory", "location": "Physics Lab",
            "title": "Broken oscilloscope", "description": "Screen stays blank."})
        self.assertEqual(response.status_code, 302)
        self.assertIn(b"Broken oscilloscope", self.client.get("/student/complaints").data)
        row = self.query("SELECT student_id, status FROM complaints WHERE title = ?",
                         ("Broken oscilloscope",))
        self.assertEqual(row, [(2, "Pending")])

    def test_tc2_admin_filters_and_updates_status(self):
        self.login("admin", "admin123")
        page = self.client.get("/admin/complaints?status=Pending&category=Classroom").data
        self.assertIn(b"Projector not working", page)
        self.assertNotIn(b"Faulty power socket", page)

        for new_status in ("In Progress", "Resolved"):
            response = self.post("/admin/complaints/1/status",
                                 {"new_status": new_status, "remark": "Checked"})
            self.assertEqual(response.status_code, 302)
            self.assertEqual(self.status_of(1), new_status)
        logs = self.query("SELECT COUNT(*) FROM status_logs WHERE complaint_id = 1")
        self.assertEqual(logs[0][0], 2)

    def test_tc3_summary_counts_match_database(self):
        self.login("admin", "admin123")
        page = " ".join(self.client.get("/admin/summary").get_data(as_text=True).split())
        # Seed data: 2 Pending, 1 In Progress, 1 Resolved, 4 in total.
        self.assertIn("<th>All</th><th>2</th><th>1</th><th>1</th><th>4</th>", page)
        self.assertIn("<td>Internet</td><td>0</td><td>1</td><td>0</td><td>1</td>", page)

    # ---- negative tests ------------------------------------------------
    def test_tc4_missing_and_invalid_fields_are_rejected(self):
        self.login("ali", "student123")
        response = self.post("/student/complaints/new", {
            "category": "Parking", "location": "Gate", "title": "   ",
            "description": "x" * 1001})
        self.assertEqual(response.status_code, 400)
        for message in (b"Choose a valid category.", b"Title is required.",
                        b"Description must be 1000 characters or fewer."):
            self.assertIn(message, response.data)
        self.assertEqual(self.query("SELECT COUNT(*) FROM complaints")[0][0], 4)

    def test_tc5_invalid_status_changes_are_rejected(self):
        self.login("admin", "admin123")
        # (complaint id, requested status): skip a step, reopen resolved, unknown value
        for complaint_id, new_status in ((1, "Resolved"), (3, "Pending"), (1, "Deleted")):
            before = self.status_of(complaint_id)
            response = self.post(f"/admin/complaints/{complaint_id}/status",
                                 {"new_status": new_status})
            self.assertEqual(response.status_code, 400)
            self.assertEqual(self.status_of(complaint_id), before)

    def test_tc6_unauthorized_access_is_blocked(self):
        # Not logged in: sent to the login page.
        response = self.client.get("/admin/summary")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith("/login"))

        self.login("ali", "student123")
        self.assertEqual(self.client.get("/admin/complaints").status_code, 403)
        response = self.post("/admin/complaints/1/status", {"new_status": "In Progress"})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.status_of(1), "Pending")
        # Complaint 3 belongs to Sara.
        self.assertEqual(self.client.get("/student/complaints/3").status_code, 404)

    def test_tc7_wrong_password_and_missing_csrf_token(self):
        response = self.login("ali", "wrong")
        self.assertEqual(response.status_code, 401)
        self.assertIn(b"Invalid username or password.", response.data)
        response = self.client.post("/login",
                                    data={"username": "ali", "password": "student123"})
        self.assertEqual(response.status_code, 400)

    # ---- database ------------------------------------------------------
    def test_tc8_export_restores_and_stays_within_table_limit(self):
        dump = export(self.db_path, Path(self.tmp.name) / "dump.sql")
        copy = sqlite3.connect(":memory:")
        copy.executescript(dump.read_text(encoding="utf-8"))
        tables = {r[0] for r in copy.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
            " AND name NOT LIKE 'sqlite_%'")}
        self.assertEqual(tables, {"users", "complaints", "status_logs"})
        self.assertEqual(copy.execute("SELECT COUNT(*) FROM complaints").fetchone()[0], 4)
        copy.close()


if __name__ == "__main__":
    unittest.main()
