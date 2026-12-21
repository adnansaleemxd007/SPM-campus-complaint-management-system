BEGIN TRANSACTION;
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
INSERT INTO "complaints" VALUES(1,2,'Classroom','Block A, Room 12','Projector not working','The projector does not turn on during lectures.','Pending','2026-12-14 01:47:19','2026-12-14 01:47:19');
INSERT INTO "complaints" VALUES(2,2,'Internet','Library, 2nd floor','Wi-Fi keeps disconnecting','The connection drops every few minutes.','In Progress','2026-12-14 01:47:19','2026-12-14 01:47:19');
INSERT INTO "complaints" VALUES(3,3,'Furniture','Block B, Room 4','Broken chairs','Three chairs have broken back rests.','Resolved','2026-12-14 01:47:19','2026-12-14 01:47:19');
INSERT INTO "complaints" VALUES(4,3,'Electricity','Computer Lab 1','Faulty power socket','The socket near workstation 7 sparks when used.','Pending','2026-12-14 01:47:19','2026-12-14 01:47:19');
CREATE TABLE status_logs (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id INTEGER NOT NULL REFERENCES complaints(id),
    changed_by   INTEGER NOT NULL REFERENCES users(id),
    old_status   TEXT NOT NULL,
    new_status   TEXT NOT NULL,
    remark       TEXT NOT NULL DEFAULT '' CHECK (length(remark) <= 500),
    changed_at   TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
INSERT INTO "status_logs" VALUES(1,2,1,'Pending','In Progress','Technician assigned.','2026-12-14 01:47:19');
INSERT INTO "status_logs" VALUES(2,3,1,'Pending','In Progress','Technician assigned.','2026-12-14 01:47:19');
INSERT INTO "status_logs" VALUES(3,3,1,'In Progress','Resolved','Work completed.','2026-12-14 01:47:19');
CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name     TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('student', 'admin'))
);
INSERT INTO "users" VALUES(1,'admin','pbkdf2:sha256:1000000$vEXNSGricsy4WmR1$f7e67a2df159c77b3c4cd260458ffc91aa1a6b456f5a5ac1f9ce118cafb83e77','Campus Administrator','admin');
INSERT INTO "users" VALUES(2,'ali','pbkdf2:sha256:1000000$DTdthSpsToyf5Nbi$9c03ec8e6b7daed3681a7f2093f9e445c346e5a54a1dfa1c2e07e989af46fd9d','Ali Khan','student');
INSERT INTO "users" VALUES(3,'sara','pbkdf2:sha256:1000000$vzOGxQgnvN7TMTDM$a8e84aec68174107a3e691100c5b77bfc4fbaa49b8fa2027942b7ac2bab0c3b4','Sara Ahmed','student');
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('users',3);
INSERT INTO "sqlite_sequence" VALUES('complaints',4);
INSERT INTO "sqlite_sequence" VALUES('status_logs',3);
COMMIT;
