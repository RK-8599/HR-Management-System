# Roadmap

This release turns the core HR system into a full HR product. The guiding
principle is **depth over breadth**: ship a coherent set of features that each
work end-to-end, rather than many shallow ones.

## Delivered in this release

### People & self-service
- Company **directory** (open to all staff) and a reporting **org chart**.
- **Announcements** with a company-wide feed and dashboard surfacing.
- In-app **notification centre** with unread counts and "mark all read".

### Time & leave
- **Half-day leave** and leave that **accrues monthly** with configurable
  **carry-forward** caps and pro-rating for mid-year joiners.
- **Attendance-correction requests**: an employee asks to add or fix a past
  day; a manager or HR approves, which writes the attendance record.

### Payroll
- Reusable **salary components** (earnings/deductions such as HRA, PF, tax) and
  a per-employee **salary structure**, snapshotted onto each payslip.
- Gross/net breakdown and a generated **PDF payslip**.

### Lifecycle & records
- **Onboarding / offboarding checklists** from reusable templates, with
  per-item completion tracking and progress.
- **Employee documents**: upload contracts, ID proofs and certificates with
  per-document visibility and access-controlled download.

### Insight & integration
- **Reports dashboard**: headcount trend, attrition, average tenure, leave
  utilisation, attendance mix and payroll cost by department — rendered as
  server-side SVG (no third-party chart scripts, strict CSP intact).
- Read-only, token-authenticated **REST API** that respects role scoping.

### Experience & security
- A refreshed, responsive **design system** with a built-in **light/dark theme**.
- Sensitive-event **alerting** to HR admins (role changes, bulk export, MFA
  removal) layered on the existing append-only audit log.

Every item above ships with automated tests and runs on both SQLite and MySQL.

## Planned next (larger subsystems)

These are genuine modules, each worth its own focused branch rather than a
half-built inclusion here:

1. **Applicant tracking (ATS)** — job postings, candidate pipeline, interview
   stages and scorecards.
2. **Performance reviews** — goal/OKR cycles, self and manager reviews, ratings.
3. **Single sign-on (SSO)** — SAML / OIDC ("Sign in with Google/Microsoft") and
   WebAuthn passkeys as a stronger second factor.
4. **Multi-tenancy** — multiple companies in one deployment with isolated data.

## Also under consideration

- Shift/roster scheduling and timesheets.
- Background jobs (Celery + Redis) for email, PDF and scheduled reports.
- Internationalisation beyond the current currency/locale configuration.
- Scheduled exports and a data-retention / erasure workflow.
