# Architecture and constraint check

    Browser -> Flask (app.py) -> Module 1 / 2 / 3 -> sqlite3 -> campus.db

## Database

    users 1 ---< complaints 1 ---< status_logs >--- 1 users (changed_by)

Exact definitions are in `schema.sql`. Categories are a CHECK constraint, not a table.
The "facility" is the category plus a free-text location.

## The 12 limitations

| # | Limitation | How it is met | Where to check |
|---|---|---|---|
| 1 | 3-day scope | About a dozen small source and template files, one dependency to install | README.md |
| 2 | Max 3 modules | Authentication, Student complaints, Admin management | modules/ |
| 3 | One database type | SQLite only, no cache store | db.py |
| 4 | Max 2 roles | `CHECK (role IN ('student','admin'))` | schema.sql |
| 5 | Max 5 tables | 3: users, complaints, status_logs | schema.sql, test TC8 |
| 6 | No AI/ML/automation APIs | None used | requirements.txt, modules/ |
| 7 | No external APIs, payments, cloud | Local server and file; no CDN links or web fonts | templates/, static/ |
| 8 | 3+ working functionalities | Submit, track, filter, update status, summary | tests TC1-TC3 |
| 9 | Auditable code | Plain SQL, no ORM, comments on business rules | modules/ |
| 10 | Max 2 extras | 1 extra: status history with remarks | README.md |
| 11 | Progress evidence | Milestone log | CHANGELOG.md |
| 12 | 3+ tests, 1+ negative | 8 tests, 4 of them negative (TC4-TC7) | tests/, docs/TEST_PLAN.md |

`sqlite_sequence`, which SQLite creates itself for AUTOINCREMENT counters, is not an
application table.
