# Project report — PeopleHub HR Management System
**Task ID:** PY-EN-001
**Domain:** Enterprise / Human Resource Management
**Technology:** Python, Django, MySQL, HTML, CSS, JavaScript
**Student:** [Your name]
**Institution:** [Your college]
**Internship:** Python Full Stack

## Abstract
PeopleHub provides a centralized workspace for managing employee details, departments, attendance, leave requests and payroll records. It replaces separate manual records with linked database entries and a web dashboard. HR administrators can manage records and review requests, while employees have controlled access to their own information and can request leave.

## Problem statement
Maintaining employee information in different spreadsheets or registers makes it difficult to locate records, check attendance, monitor leave requests and review payroll. An integrated web application simplifies these activities and reduces duplicate entries.

## Objectives
- Store employees and departments in a relational database.
- Allow HR users to add, view, update and delete appropriate records.
- Record daily attendance with duplicate prevention.
- Support leave requests and HR decisions.
- Record monthly payroll and calculate net salary.
- Restrict employee access to personal information.
- Display key HR metrics and export records into CSV.

## Design and implementation
The frontend uses Django HTML templates with custom responsive CSS and small JavaScript enhancements. Django's URL routing sends each request to a view. Views check authorization, handle forms and use the ORM to interact with the database. Django forms validate input before saving. Django authentication manages user accounts, password hashing and sessions; POST forms use CSRF tokens. MySQL is the submission database; SQLite is supported as an easier local demo option.

## Entity relationship diagram
```text
Department (1) ──── (N) Employee (1) ──── (N) Attendance
                            │
                            ├──────────── (N) LeaveRequest
                            ├──────────── (N) Payroll
                            └──── optional ── Django User
```

## Modules
1. **Authentication:** HR and employee sign-in, sign-out and permission checks.
2. **Dashboard:** active employee count, present today, pending leaves and recorded monthly payroll with team distribution.
3. **Employees and departments:** create, read, update, delete, search and status filtering.
4. **Attendance:** employee/date/status records, with one record per employee/day.
5. **Leave management:** employees request leave, HR staff review and approve/reject pending requests.
6. **Payroll:** basic salary plus allowances minus deductions, with paid/unpaid status and one entry per employee/month.
7. **Employee portal:** view own profile, recent attendance, pay and leave activity.
8. **Report export:** download filtered CSV lists.

## Test cases
| Test | Expected result |
|---|---|
| Invalid login | Login is rejected |
| Valid administrator login | Dashboard opens |
| Employee add/edit/delete | Record changes are saved |
| Duplicate daily attendance | Form rejects the duplicate |
| Future attendance date | Form is rejected |
| Leave request and HR approval | Status changes from Pending to Approved |
| Employee attempts HR payroll access | Permission denied |
| Employee attempts to access other employee profile | Permission denied |
| Basic 10000, allowances 1000 and deductions 500 | Net salary = 10500 |
| Delete department with employees | Deletion prevented |
| Export list | CSV download |
Automated test suite: nine tests passed with SQLite in development. MySQL server integration must be verified locally following README.md.

## Suggested demonstration
1. Login as HR administrator.
2. Show the dashboard.
3. Add a fictional employee and view their profile.
4. Record attendance for today.
5. Add a leave request, then approve it.
6. Record payroll and check the net salary.
7. Show a CSV export and MySQL database tables.
8. Optional: log in with a linked employee account and submit a leave request.

## Limitations and future enhancements
The application is an educational local prototype. It does not implement tax compliance, actual payments, a full audit log, automatic attendance hardware integration, an organization-wide permission matrix, or production hosting. These can be added according to future requirements.

## Conclusion
PeopleHub demonstrates full-stack web development using Python and Django, relational data modeling, templates, authentication, form validation and CRUD operations. The project centralizes common HR workflows and can be extended as needed.

**Review before submission:** Fill in the student/institution details yourself, verify every requirement against the full internship brief, test the actual MySQL connection and add your own screenshots and observations.
