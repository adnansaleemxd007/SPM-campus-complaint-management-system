# Test plan and results

## Automated

    python -m unittest -v

Each test builds its own temporary database from the sample data.

Recorded run (14 Dec 2026, Linux, Python 3.13, Flask 3.1.3): **8 of 8 passed**.
Re-run on your own machine before submitting and record that result too.

| ID | Type | Scenario | Expected | Actual |
|---|---|---|---|---|
| TC1 | Positive | Student submits a valid complaint | Saved as Pending under that student and listed | As expected, pass |
| TC2 | Positive | Admin filters, then moves #1 to In Progress and Resolved | Filter narrows list; status changes; 2 history rows | As expected, pass |
| TC3 | Positive | Summary on sample data | 2 Pending, 1 In Progress, 1 Resolved, total 4 | As expected, pass |
| TC4 | **Negative** | Bad category, blank title, 1001-character description | HTTP 400, error messages, nothing saved | As expected, pass |
| TC5 | **Negative** | Pending to Resolved, reopen Resolved, unknown status | HTTP 400, status unchanged | As expected, pass |
| TC6 | **Negative** | Anonymous user, student on admin pages, student reading another's complaint | Login redirect, 403, 404 | As expected, pass |
| TC7 | **Negative** | Wrong password; login without CSRF token | 401; 400 | As expected, pass |
| TC8 | Positive | Export SQL and load it into an empty database | 3 tables, 4 complaints | As expected, pass |

## Manual steps for a live demonstration

Start with `python seed.py --reset`, then `python app.py`. Fill in the last column yourself.

| ID | Steps | Expected | Your result |
|---|---|---|---|
| M1 | Log in as ali. New complaint: Laboratory, "Physics Lab", a title and description. Submit. | "Complaint submitted." and a Pending row | |
| M2 | Log out. Log in as admin. Filter Status = Pending. Open the new complaint. Choose In Progress, add a remark, Update. | Success message and a history entry | |
| M3 | Open Summary. | Pending 2, In Progress 2, Resolved 1, total 5 | |
| M4 (negative) | As ali, submit with only spaces in Title (fill the rest). | "Title is required." and nothing saved | |
| M5 (negative) | While logged in as ali, type /admin/summary in the address bar. | "403 Forbidden" | |
| M6 (negative) | As admin, open a Resolved complaint. | No update form; "cannot be changed" | |

A browser run of M1 to M3 was done during the build (with an extra line in the
description) and matched the expected results.
