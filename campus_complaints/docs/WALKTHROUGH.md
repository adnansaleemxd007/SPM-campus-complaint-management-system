# Code walkthrough

## How a request flows

1. `app.py` receives it. For a POST, `check_csrf` compares the form token with the session.
2. `load_user` (auth.py) reads `session["user_id"]` and puts the user row in `g.user`.
3. `@role_required(...)` allows the route, redirects to login, or returns 403.
4. The route runs a parameterised SQL query (`?` placeholders) and renders a template.

## Module 1: Authentication and role access (modules/auth.py)

| Route | What it does |
|---|---|
| GET/POST /login | Looks up the username, checks the password hash, stores the user id in the session |
| POST /logout | Clears the session |
| GET /home | Sends each role to its own start page |

Passwords are stored only as salted PBKDF2 hashes.

## Module 2: Complaint submission and tracking (modules/complaints.py)

| Route | Query |
|---|---|
| GET /student/complaints | SELECT ... WHERE student_id = current user |
| GET/POST /student/complaints/new | validate(), then INSERT |
| GET /student/complaints/<id> | SELECT by id AND student_id, then the history |

Rules: all fields required, with length limits; the owner comes from the session and the
status from the database default, so a student cannot set either one.

## Module 3: Admin management and summary (modules/admin.py)

| Route | Query |
|---|---|
| GET /admin/complaints | SELECT with optional status and category conditions |
| GET /admin/complaints/<id> | Complaint and history |
| POST /admin/complaints/<id>/status | UPDATE complaints and INSERT status_logs in one transaction |
| GET /admin/summary | SELECT category, status, COUNT(*) ... GROUP BY category, status |

Rule: `NEXT_STATUSES` allows only Pending -> In Progress -> Resolved.

## Questions you may be asked

- **How do you stop SQL injection?** User input is passed only through `?` placeholders.
- **What stops script injection in a description?** Jinja escapes all template values.
- **Why `AND status = ?` in the UPDATE?** If another admin changed it first, no row
  matches, and no false history entry is written.
- **Why CSRF tokens?** So another website cannot submit forms using your logged-in session.
- **Why no categories table?** The list is fixed and small.

## Practice changes

- Add a category "Washroom": edit `CATEGORIES` in db.py and the CHECK in schema.sql,
  then run `python seed.py --reset` (this wipes data).
- Allow reopening: change `NEXT_STATUSES["Resolved"]` to `("In Progress",)`. The page text
  adapts, but TC5 will then fail until you update it, which shows the test guards the rule.
