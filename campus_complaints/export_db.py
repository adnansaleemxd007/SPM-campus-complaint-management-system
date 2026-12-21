"""Export schema and data to a plain SQL file: python export_db.py"""
import sys

from db import BASE_DIR, DEFAULT_DB, connect

OUTPUT = BASE_DIR / "exports" / "campus_export.sql"


def export(db_path=DEFAULT_DB, output=OUTPUT):
    conn = connect(db_path)
    output.parent.mkdir(exist_ok=True)
    output.write_text("\n".join(conn.iterdump()) + "\n", encoding="utf-8")
    conn.close()
    return output


if __name__ == "__main__":
    if not DEFAULT_DB.exists():
        sys.exit("No database found. Run 'python seed.py' first.")
    print(f"Exported to {export()}")
