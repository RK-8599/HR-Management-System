# Features — full product tour

PeopleHub is organised around three audiences: the **HR workspace** (HR Admin,
HR Officer, Payroll Officer, Auditor), the **manager** view, and **employee
self-service**. The navigation adapts to what each account is allowed to see.

All screenshots below are of the running application with **fictional demo data**,
captured in the default light theme unless noted.

---

## Sign in

![Login](images/login.png)

- Single sign-in page for everyone (employees, managers, HR). The Django admin
  redirects here too, so account lockout and MFA can't be bypassed.
- **Forgot password** self-service by email; new employees set their password
  from an HR invitation link.
- Accounts lock after repeated failed attempts (see `SECURITY.md`).

---

## Dashboard (HR)

![Dashboard](images/dashboard.png)

A workforce overview scoped to the viewer's permissions: active headcount and
department spread, who's working today, pending leave, and the month's net
payroll. Below that: department distribution, recent joiners, the latest
**announcements**, and recent leave requests. The top bar carries global
search, a **notifications** bell with unread count, a **theme toggle** and the
account menu.

---

## Reports & analytics (HR)

![Reports](images/reports.png)

KPI tiles (headcount, exits this year, average tenure, pending leave, monthly
net payroll) over a set of charts: headcount trend, new joiners, employees by
department, leave utilisation by type, attendance mix, and payroll cost by
department. **All charts are rendered server-side as SVG**, so the strict
Content-Security-Policy needs no third-party chart scripts.

---

## Employees & profile

![Employees](images/employees.png)

Searchable, filterable, paginated directory with CSV export. Each profile is a
full record:

![Employee profile](images/employee-profile.png)

- Core details and (for privileged roles) monthly salary.
- **Leave balance** with accrual and carry-forward.
- Recent attendance and leave.
- **Salary structure** — the recurring earning/deduction components.
- **Documents** — contracts, ID proofs and certificates, with access-controlled
  download and per-document visibility.
- Recent salary records with gross/net and a payslip link.

---

## Org chart & directory

| Org chart | Company directory |
|---|---|
| ![Org chart](images/org-chart.png) | ![Directory](images/directory.png) |

The org chart is built from the manager relationship; the directory is a
company-wide, searchable people list open to every signed-in employee.

---

## Leave

![Leave](images/leaves.png)

Submit → approve / reject / cancel, with **leave balances** per type, **half-day**
requests, and holidays/weekends excluded from the day count. Nobody can decide
their own request.

---

## Payroll & payslips

![Payroll](images/payroll.png)

Monthly records with live net calculation and a **"Run monthly payroll"** bulk
action. Paid records are locked. Each record produces a payslip with a full
earnings/deductions breakdown and a downloadable **PDF**:

![Payslip](images/payslip.png)

---

## Onboarding & offboarding

![Onboarding](images/onboarding.png)

Assign a reusable checklist (joining or exit) to an employee and track each task
to completion, with a progress bar. The same checklist appears on the employee's
profile.

---

## Announcements & notifications

| Announcements | Attendance corrections |
|---|---|
| ![Announcements](images/announcements.png) | ![Corrections](images/regularizations.png) |

HR posts company announcements, which notify active employees and appear on the
dashboard. Employees can request an **attendance correction** for a past day,
which a manager or HR approves to write the record.

---

## Audit log

![Audit log](images/audit-log.png)

Append-only, field-level before/after values, actor and IP, searchable and
exportable. Security-sensitive events (role changes, bulk export, MFA removal)
also raise a notification to HR administrators.

---

## Manager view

![Manager team](images/manager-team.png)

"My team": direct reports, who's on leave, and approve/reject for their own
reports — no HR permissions required.

---

## Employee self-service

![Employee portal](images/employee-portal.png)

Employees see only themselves: profile, leave balance, attendance with check
in/out, own documents and payslips, request leave, and fix a missed attendance
day.

---

## Dark mode & responsive

| Dark mode | Mobile |
|---|---|
| ![Dark mode](images/dashboard-dark.png) | ![Mobile](images/mobile-dashboard.png) |

A built-in light/dark theme (remembered per device) and a responsive layout: the
sidebar collapses to a drawer and tables scroll on small screens.

---

## REST API

A read-only, token-authenticated JSON API under `/api/` mirrors the web app's
role scoping. See [`API.md`](API.md).
