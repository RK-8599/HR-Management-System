# PeopleHub — HR Management System

PeopleHub is a role-based HR management web application built with Django and
MySQL. It manages employees, departments, attendance, leave, payroll and
employee self-service, with the access control, auditability and operational
hardening expected of a production HR product.

> **Status:** reference / educational product build. It is secure by design and
> covered by automated tests and a penetration test (see
> [`docs/SECURITY_AUDIT.md`](docs/SECURITY_AUDIT.md)), but you should run your own
> independent security review and load testing before holding real employee data.

---

## Highlights

- **Role-based access control** — six distinct actor types, not one "admin".
- **Separation of duties** — nobody approves their own leave or processes their
  own pay; salary is a separate permission from the rest of HR.
- **Tamper-evident audit log** — every data and authentication event is recorded
  append-only, with field-level before/after values and the actor's IP.
- **Two-step sign-in (TOTP)** — required for anyone who can see other people's
  data; recovery codes included.
- **Defence in depth** — account lockout, strict Content-Security-Policy,
  HSTS, `__Host-` cookies, CSRF everywhere, per-request DB transactions.
- **Operational** — Docker/Compose stack (nginx + gunicorn + MySQL), health
  checks, structured JSON logs, CI on every push.

---

## Screens

| Dashboard | Employees | Payroll |
|---|---|---|
| ![Dashboard](docs/images/02-dashboard.png) | ![Employees](docs/images/03-employees.png) | ![Payroll](docs/images/04-payroll.png) |

| Leave requests | Attendance | Audit log |
|---|---|---|
| ![Leave](docs/images/05-leaves.png) | ![Attendance](docs/images/06-attendance.png) | ![Audit log](docs/images/10-audit-log.png) |

| Employee self-service | Manager's team | Payslip |
|---|---|---|
| ![Portal](docs/images/17-employee-portal.png) | ![Team](docs/images/16-manager-team.png) | ![Payslip](docs/images/19-payslip.png) |

See [`docs/FEATURES.md`](docs/FEATURES.md) for the full screen-by-screen tour,
including mobile views and the security pages.

---

## Who can do what

| Role | Sees | Can do |
|---|---|---|
| **HR Admin** | Everything incl. salary & audit log | Full CRUD on all HR data, approve leave, run payroll |
| **HR Officer** | People, attendance, leave (no pay) | Manage attendance & leave, approve leave |
| **Payroll Officer** | People & salary | Record and pay payroll only |
| **Auditor** | Everything, read-only | View and export; change nothing |
| **Manager** | Their own reports | Approve their team's leave, see their attendance |
| **Employee** | Only themselves | Check in/out, request leave, view own payslips |

Roles are Django groups, created automatically after migration and editable in
the admin. Full matrix and rationale: [`docs/SECURITY.md`](docs/SECURITY.md).

---

## Quick start (local demo, SQLite)

Requires Python 3.12+.

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt      # Windows: .venv\Scripts\python.exe
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py seed_demo                      # optional fictional data
.venv/bin/python manage.py runserver
```

Open http://127.0.0.1:8000/ and sign in. Windows users can double-click
`start_demo.bat` instead.

> `manage.py` runs in **development** mode (DEBUG on, MFA optional) so the demo
> is easy to run. A served app (gunicorn/uWSGI) always runs in **production**
> mode unless `DJANGO_ENV=development` is set — see below.

## Run with MySQL / in production

The app reads all configuration from the environment. Copy `.env.example` to
`.env` and fill it in. Full instructions, including the Docker Compose stack
(nginx + TLS, gunicorn, MySQL), are in [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

```bash
cp .env.example .env      # then edit
docker compose up -d --build
```

---

## Documentation

| Document | What's in it |
|---|---|
| [`docs/FEATURES.md`](docs/FEATURES.md) | Full feature tour with every screen |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | System design, layers, request flow, how it scales |
| [`docs/DATABASE.md`](docs/DATABASE.md) | Data model, ER diagram, constraints, migrations |
| [`docs/SECURITY.md`](docs/SECURITY.md) | Access-control model, controls, threat model |
| [`docs/SECURITY_AUDIT.md`](docs/SECURITY_AUDIT.md) | Penetration-test report (VAPT) |
| [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) | Configuration, Docker, operating the service |
| [`docs/TESTING.md`](docs/TESTING.md) | How to run and read the test suite |
| [`docs/BUGFIXES.md`](docs/BUGFIXES.md) | The defects fixed from the original prototype |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Local setup, coding standards, CI gates |

---

## Technology

Django 5.2 · MySQL 8 (SQLite for local demo) · gunicorn · nginx · WhiteNoise ·
django-axes (lockout) · django-otp (TOTP MFA) · Docker · GitHub Actions.

## Tech at a glance

- **~2,700 lines** of application code, **58 automated tests**, **94% coverage**,
  passing on both SQLite and MySQL.
- CI runs `ruff`, `bandit`, `pip-audit`, Django deploy checks and the full test
  matrix on every push.
