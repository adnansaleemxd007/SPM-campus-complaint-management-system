-- Campus Complaint and Maintenance Management System
-- SQLite schema: 3 tables (project limit is 5).

CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name     TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('student', 'admin'))
);

CREATE TABLE complaints (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES users(id),
    category    TEXT NOT NULL CHECK (category IN
                ('Classroom', 'Laboratory', 'Furniture', 'Electricity', 'Internet', 'Other')),
    location    TEXT NOT NULL CHECK (length(trim(location)) BETWEEN 1 AND 100),
    title       TEXT NOT NULL CHECK (length(trim(title)) BETWEEN 1 AND 100),
    description TEXT NOT NULL CHECK (length(trim(description)) BETWEEN 1 AND 1000),
    status      TEXT NOT NULL DEFAULT 'Pending'
                CHECK (status IN ('Pending', 'In Progress', 'Resolved')),
    created_at  TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- One row per status change (the history shown on a complaint page).
CREATE TABLE status_logs (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id INTEGER NOT NULL REFERENCES complaints(id),
    changed_by   INTEGER NOT NULL REFERENCES users(id),
    old_status   TEXT NOT NULL,
    new_status   TEXT NOT NULL,
    remark       TEXT NOT NULL DEFAULT '' CHECK (length(remark) <= 500),
    changed_at   TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
