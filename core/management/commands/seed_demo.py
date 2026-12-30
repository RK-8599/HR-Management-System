"""Fictional sample records for a local demo. Safe to run again."""
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from core.models import Attendance, Department, Employee, LeaveRequest, Payroll, working_dates

DEPARTMENTS = [
    ("Engineering", "Software development and technology"),
    ("Human Resources", "People operations and recruitment"),
    ("Finance", "Accounting and financial operations"),
    ("Operations", "Business operations and support"),
]
EMPLOYEES = [
    ("EMP001", "Ananya", "Rao", "Engineering", "Engineering Manager", 45000, None),
    ("EMP002", "Arjun", "Mehta", "Engineering", "UI Developer", 42000, "EMP001"),
    ("EMP003", "Meera", "Iyer", "Human Resources", "HR Executive", 38000, None),
    ("EMP004", "Vikram", "Shah", "Finance", "Accountant", 40000, None),
    ("EMP005", "Nila", "Kumar", "Operations", "Operations Associate", 32000, None),
    ("EMP006", "Kiran", "Das", "Engineering", "QA Analyst", 35000, "EMP001"),
]
LEAVES = [
    ("EMP002", "pending", "casual", 3, "Personal appointment"),
    ("EMP003", "approved", "annual", 5, "Planned holiday"),
    ("EMP005", "pending", "casual", 7, "Family event"),
]


class Command(BaseCommand):
    help = "Add fictional departments, employees, attendance, leave and payroll examples."

    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.localdate()
        departments = {name: Department.objects.get_or_create(name=name, defaults={"description": text})[0]
                       for name, text in DEPARTMENTS}
        people = {}
        for i, (code, first, last, department, role, salary, manager) in enumerate(EMPLOYEES):
            person, _ = Employee.objects.get_or_create(employee_id=code, defaults={
                "first_name": first, "last_name": last, "email": f"{first}.{last}@example.com".lower(),
                "department": departments[department], "designation": role, "manager": people.get(manager),
                "joined_on": today - timedelta(days=140 - i * 17), "monthly_salary": Decimal(salary)})
            people[code] = person
            on_leave = person.leaves.filter(status="approved", start_date__lte=today, end_date__gte=today).exists()
            Attendance.objects.get_or_create(employee=person, date=today, defaults={
                "status": "leave" if on_leave else "present" if i < 5 else "absent", "remarks": "Demo record"})
            Payroll.objects.get_or_create(employee=person, month=today.replace(day=1), defaults={
                "basic_salary": person.monthly_salary, "allowances": Decimal(2000), "deductions": Decimal(500),
                "paid": i < 4, "paid_at": timezone.now() if i < 4 else None})
        for code, status, leave_type, offset, reason in LEAVES:
            if people[code].leaves.exists():
                continue
            # The first two working days on or after the offset.
            start, end = working_dates(today + timedelta(days=offset), today + timedelta(days=offset + 30))[:2]
            LeaveRequest.objects.create(employee=people[code], start_date=start, end_date=end, status=status,
                                        leave_type=leave_type, reason=reason)
        self.stdout.write(self.style.SUCCESS("Fictional demo records are ready. Use your existing login account."))
