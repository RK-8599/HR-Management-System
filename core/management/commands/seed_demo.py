"""Seed fictional sample records for a local demo; no real employee data."""
from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import Department, Employee, Attendance, LeaveRequest, Payroll


class Command(BaseCommand):
    help = "Add fictional departments, employees, attendance, leave and payroll examples."

    def handle(self, *args, **options):
        today = timezone.localdate()
        departments = {}
        for name, description in [
            ("Engineering", "Software development and technology"),
            ("Human Resources", "People operations and recruitment"),
            ("Finance", "Accounting and financial operations"),
            ("Operations", "Business operations and support"),
        ]:
            departments[name], _ = Department.objects.get_or_create(name=name, defaults={"description": description})

        samples = [
            ("EMP001", "Ananya", "Rao", "Engineering", "Software Engineer", 45000),
            ("EMP002", "Arjun", "Mehta", "Engineering", "UI Developer", 42000),
            ("EMP003", "Meera", "Iyer", "Human Resources", "HR Executive", 38000),
            ("EMP004", "Vikram", "Shah", "Finance", "Accountant", 40000),
            ("EMP005", "Nila", "Kumar", "Operations", "Operations Associate", 32000),
            ("EMP006", "Kiran", "Das", "Engineering", "QA Analyst", 35000),
        ]
        employees = []
        for i, (code, first, last, department, role, salary) in enumerate(samples):
            employee, _ = Employee.objects.get_or_create(employee_id=code, defaults={
                "first_name": first, "last_name": last, "email": f"{first.lower()}.{last.lower()}@example.com",
                "department": departments[department], "designation": role, "joined_on": today - timedelta(days=140 - i * 17),
                "monthly_salary": Decimal(salary),
            })
            employees.append(employee)
            Attendance.objects.get_or_create(employee=employee, date=today, defaults={
                "status": "present" if i < 5 else "absent",
                "remarks": "Demo record",
            })
            Payroll.objects.get_or_create(employee=employee, month=today.replace(day=1), defaults={
                "basic_salary": employee.monthly_salary, "allowances": Decimal("2000.00"),
                "deductions": Decimal("500.00"), "paid": i < 4,
            })
        for index, status, leave_type, offset, reason in [
            (0, "pending", "casual", 3, "Personal appointment"),
            (2, "approved", "annual", 5, "Planned holiday"),
            (4, "pending", "casual", 7, "Family event"),
        ]:
            start = today + timedelta(days=offset)
            LeaveRequest.objects.get_or_create(employee=employees[index], start_date=start, end_date=start+timedelta(days=1),
                defaults={"status": status, "leave_type": leave_type, "reason": reason})
        self.stdout.write(self.style.SUCCESS("Fictional demo records are ready. Use your existing login account."))
