# Features — full product tour

PeopleHub is organised around three audiences: the **HR workspace** (HR Admin,
HR Officer, Payroll Officer, Auditor), the **manager** view, and **employee
self-service**. The navigation adapts to what each account is allowed to see.

All screenshots below are of the running application with fictional demo data.

---

## Sign in & account recovery

![Login](images/01-login.png)

- Single sign-in page for everyone (employees, managers, HR). The Django admin
  redirects here too, so lockout and MFA can't be bypassed.
- **Forgot password** self-service by email.
- Accounts lock after repeated failures (see Security).

![Password reset](images/14-password-reset.png)

---

## Dashboard (HR)

![Dashboard](images/02-dashboard.png)

Workforce overview, scoped to the viewer's permissions:

- Active-employee count and department spread.
- Working-today count (present/half-day among active staff).
- Pending leave awaiting review.
- Recorded net payroll for the month.
- Department distribution bars and the most recently joined staff.
- Latest leave submissions.

Cards a role may not see (e.g. payroll for an HR Officer) are simply hidden.

---

## Employees

![Employees](images/03-employees.png)

- Searchable, filterable, paginated directory.
- Add / edit / deactivate; CSV export of the current filtered view.
- Each employee has a department, designation, manager, joining date, status
  and an optional login account.

![Employee form](images/11-employee-form.png)

The profile page shows personal details, leave balance, recent attendance,
recent leave and (to those allowed) salary and payslips. HR can **invite** the
employee to self-service from here.

![Employee profile](images/07-employee-profile.png)

---

## Departments

![Departments](images/08-departments.png)

Teams with a live active-employee count. A department that still has employees
cannot be deleted.

---

## Attendance

![Attendance](images/06-attendance.png)

- Daily status: present / absent / half-day / on-leave, with optional check-in
  and check-out times.
- One record per employee per day (enforced in the database).
- Can't be recorded for a future date, before someone joined, after they left,
  or marked "present" on an approved-leave day.
- Employees record their own via **Check in / Check out** in the portal.

---

## Leave

![Leave requests](images/05-leaves.png)

- Full workflow: submit → pending → approved / rejected / cancelled.
- **Leave balances** per type (casual, sick, annual) for the year; weekends and
  company holidays are never counted as leave.
- Overlapping requests are rejected; balance is enforced on submission.
- Approving leave reconciles that period's attendance automatically.
- Approvals are restricted to the line manager or authorised HR — **never the
  requester**.

![Request leave](images/18-request-leave.png)

---

## Payroll

![Payroll](images/04-payroll.png)

- Monthly records: basic + allowances − deductions = net, with live calculation
  in the form.
- **Run monthly payroll** generates records for everyone at their standard
  salary, then marks a whole month paid in one step.
- **Paid records are locked** — immutable and undeletable; corrections go in a
  later month. The person processing pay can't process their own.
- Per-employee **payslips**, printable / save-as-PDF.

![Payroll run](images/12-payroll-run.png)
![Payslip](images/19-payslip.png)

---

## Holidays

![Holidays](images/09-holidays.png)

Company holiday calendar. These dates are excluded from leave-day counting.

---

## Audit log

![Audit log](images/10-audit-log.png)

- Every create / update / delete and every sign-in, sign-out, failed login,
  MFA and permission change.
- Field-level before → after values; passwords are masked.
- Records the actor, their IP and a request ID.
- **Append-only** — cannot be edited or deleted, even by a superuser.
- Searchable and CSV-exportable.

---

## Manager self-service

![Manager team](images/16-manager-team.png)

Managers get a **My team** page: direct reports, who's on leave today, and their
reports' pending leave to approve or reject — without any HR permissions.

---

## Employee self-service

![Employee portal](images/17-employee-portal.png)

Employees see only themselves: profile, leave balance, attendance with check
in/out, their own payslips, and a leave-request form. They cannot see anyone
else or any HR screen.

---

## Security settings (every account)

![Security](images/15-security.png)

- Change password (signs out other sessions).
- Turn on / manage two-step sign-in (TOTP authenticator + recovery codes).
  Required for managers and HR; optional for employees.

---

## Responsive

The whole product works on mobile — the sidebar collapses and tables scroll.

| Dashboard (mobile) | Payroll (mobile) |
|---|---|
| ![Mobile dashboard](images/20-mobile-dashboard.png) | ![Mobile payroll](images/21-mobile-payroll.png) |
