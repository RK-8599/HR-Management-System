# PeopleHub — HR Management System
**Internship task:** PY-EN-001 | Python Full Stack | Django + MySQL

PeopleHub is an original local HR management application. It includes a responsive dashboard, employee and department management, attendance, leave requests, payroll and role-based employee self-service. This ZIP contains all source code, templates, CSS, database migrations, demo data generator, automated tests and instructions.

## 1. Run the project on a Windows laptop (easy demo)
1. Install **64-bit Python 3.12** if you do not have it. During installation tick “Add Python to PATH”. VS Code is optional.
2. Extract this ZIP (right-click → Extract All). Open the extracted **HR_Management_System** folder.
3. Double-click **start_demo.bat**. This creates a virtual environment, installs Django, creates the local SQLite database and asks you to create an administrator login.
4. Enter a username, email (optional), and a strong password. Confirm your password. *The terminal does not show characters while typing a password — this is normal.*
5. When asked to add fictional demo records, press Enter for Yes.
6. Open **http://127.0.0.1:8000/** in Chrome or Edge. Sign in with the administrator username and password you created.
7. Leave the terminal open while using the website. Press **Ctrl+C** to stop it. Start the project again by double-clicking the same file.

The demo mode uses SQLite so you can run the project without installing MySQL. **Your internship specifies MySQL, so configure the final submission using section 2.** The demo database and the MySQL database are separate. Demo records and accounts created in one database do not appear in the other.

## 2. Run with MySQL (required for the internship)
Before starting, install MySQL Server (8.0.16+; MySQL 8.4 LTS is suitable) and MySQL Workbench. Workbench alone is not the database server. Remember the password you choose when installing MySQL Server.

1. Start the MySQL service and connect to your local MySQL Server in MySQL Workbench.
2. Open `mysql_setup.sql` in Workbench, or execute this SQL in a new query tab:

   ```sql
   CREATE DATABASE IF NOT EXISTS hrms_db
     CHARACTER SET utf8mb4
     COLLATE utf8mb4_unicode_ci;
   ```

3. Duplicate **.env.example** into a new file named **.env** (not .env.txt). You can use VS Code, or open Command Prompt in the project folder and type `copy .env.example .env`.
4. Open .env and replace `YOUR_MYSQL_PASSWORD` with your actual MySQL password. Use quotation marks around a password containing spaces or #.

   ```env
   DB_ENGINE=mysql
   DB_NAME=hrms_db
   DB_USER=root
   DB_PASSWORD="your_actual_mysql_password"
   DB_HOST=127.0.0.1
   DB_PORT=3306
   ```

   For a dedicated database account, see the commented instructions in mysql_setup.sql.

5. Double-click **start_mysql.bat**. It installs the mysqlclient driver, migrates the MySQL database, creates your admin account when needed, and optionally loads fictional demo records.
6. Open **http://127.0.0.1:8000/**. Log in using the admin account you created for MySQL.
7. Verify in MySQL Workbench: refresh Schemas → hrms_db → Tables. You should see core_employee, core_department, core_attendance, core_leaverequest, core_payroll, auth_user and other Django tables.

Do not upload .env, .local_secret or your passwords when submitting the project.

## 3. Run manually in VS Code (alternative to the batch files)
Open the project folder in VS Code, then Terminal → New Terminal. Use Command Prompt if PowerShell activation is blocked.

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py createsuperuser
.venv\Scripts\python.exe manage.py seed_demo
.venv\Scripts\python.exe manage.py runserver
```

For MySQL, first create .env and the database as described above, and install `requirements-mysql.txt` instead of `requirements.txt`. The application automatically reads .env. On macOS/Linux, use `python3 -m venv .venv` and `.venv/bin/python` in place of the Windows Python path; mysqlclient requires your platform's MySQL client development headers.

## 4. Features and walkthrough

| Module | What you can demonstrate |
|---|---|
| Login | Secure Django password hashing, session authentication and logout |
| Dashboard | Active employees, present today, pending requests, monthly payroll, team distribution |
| Departments | Add, edit, search and delete departments without employees |
| Employees | Add, view, edit, search, filter, delete and export employees |
| Attendance | Record day, employee, present/absent/half day/on leave, remarks |
| Leave | Record requests, search/filter, approve or reject pending requests |
| Payroll | Record monthly basic pay, allowances, deductions, net salary, payment status |
| Employee portal | Employees see their own profile, attendance, salary and leave; apply for leave |
| CSV reporting | Export each filtered list for local reporting |
| Django admin | Superuser can administer accounts and all application records |

**Make an employee account:** as the superuser, open Django administration → Users → Add user. Create a user with a strong password. Leave Staff status and Superuser status unchecked. Return to Employees in PeopleHub, edit an employee, select the new account under Employee login account, then save. Sign out and sign in as the employee. The employee can access only their own HR profile and request leave. Switch back to the HR account to approve/reject.

## 5. Architecture and source code

```text
Browser (HTML, CSS, JavaScript)
              |
        Django URLs
              |
        Django views
              |
     Forms + Django ORM
              |
   MySQL / SQLite demo database
```

```text
HR_Management_System/
  manage.py                  Django command-line entry point
  hrms/
    settings.py              Environment-based database settings
    urls.py                  Main routes and login/logout
  core/
    models.py                Five domain database models
    forms.py                 Validation and forms
    views.py                 Dashboard, CRUD, approvals, portal, exports
    urls.py                  Application routes
    admin.py                 Django administration configuration
    tests.py                 Automated test cases
    migrations/              Database schema migrations
    management/commands/     Fictional data generator
    templates/               HTML pages
    static/core/style.css    Responsive interface styling
  requirements.txt           Demo dependencies
  requirements-mysql.txt     MySQL dependencies
  .env.example               Example configuration (no real secrets)
  mysql_setup.sql            MySQL database creation
  start_demo.bat             Windows SQLite launch
  start_mysql.bat            Windows MySQL launch
  run_local.bat              Shared startup script
  setup_local.py             Interactive local setup
  PROJECT_REPORT.md          Project explanation and demo checklist
```

### Database relationships
- Department 1 → many Employee records.
- Employee 1 → many Attendance, LeaveRequest and Payroll records.
- Django User 0/1 ↔ 0/1 Employee profile.
- Attendance is unique per employee/day; payroll is unique per employee/month.
- Leave date order, overlapping requests, future attendance and negative net salary are validated.

Net salary = Basic salary + Allowances − Deductions. The app records payroll amounts only: it does not calculate statutory taxes, automatically transfer money, or handle real payment processing.

## 6. Testing

From the folder, run:

```bat
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py test
```

The automated tests cover login, dashboard, record listing and CRUD, attendance constraints, HR leave approval, employee authorization, payroll calculation, CSV export and protected department deletion. Tests passed using SQLite. If .env points to MySQL, Django may require the configured user to have permission to create and remove a temporary test database.

## 7. Troubleshooting
- **Python not recognized:** install Python and add it to PATH, then reopen the terminal.
- **No module named django:** install requirements using the virtual environment Python.
- **Access denied for user:** recheck MySQL username/password in .env. A MySQL login is separate from the app login.
- **Can't connect to MySQL server:** start MySQL Server and check host/port.
- **Unknown database:** execute mysql_setup.sql in Workbench.
- **mysqlclient installation error:** use 64-bit Python 3.12 and internet access; the package has compatible Windows wheels. If necessary, install the MySQL client build dependencies for your operating system.
- **Port 8000 already in use:** stop earlier server windows or run `.venv\Scripts\python.exe manage.py runserver 8001` and open http://127.0.0.1:8001/.
- **Cannot log in:** use the account created for the currently selected database, or run `manage.py changepassword USERNAME` with the virtual environment Python.
- **No data:** run the seed_demo management command or manually add a department, then an employee.

## 8. Prepare your submission
1. Read the full internship brief and compare the required modules with this project.
2. Configure and test MySQL on your own laptop.
3. Add or edit a fictional employee, attendance record, leave request and payroll record. Take your own screenshots of the running website and MySQL tables if required.
4. Review the code and understand how routes, views, models and forms work. See PROJECT_REPORT.md for the walkthrough.
5. Submit according to your internship provider's upload instructions and AI-assistance policy. Do not include private account information, real employee data, .env, .local_secret, the SQLite database, or the .venv directory. The supplied ZIP is already clean.
6. Include a report or screenshots only if the portal asks for them.

**Scope:** This is a local educational prototype, not production HR software. The full internship requirements beyond the initial screenshot were not available. MySQL configuration is included, but a running MySQL server was not available during testing; run the steps above to verify it on your system. An actual browser preview was also unavailable, although Django rendered pages successfully in automated tests.
