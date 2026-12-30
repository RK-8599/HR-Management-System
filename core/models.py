from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Employee(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"

    employee_id = models.CharField(max_length=20, unique=True, verbose_name="Employee ID")
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80, blank=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="employees")
    designation = models.CharField(max_length=100)
    joined_on = models.DateField(default=timezone.localdate)
    monthly_salary = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, related_name="employee_profile")

    class Meta:
        ordering = ["employee_id"]

    @property
    def full_name(self):
        return (self.first_name + " " + self.last_name).strip()

    def __str__(self):
        return f"{self.employee_id} • {self.full_name}"


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"
        HALF_DAY = "half_day", "Half day"
        LEAVE = "leave", "On leave"

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="attendance")
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=10, choices=Status.choices)
    remarks = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-date", "employee__employee_id"]
        constraints = [models.UniqueConstraint(fields=["employee", "date"], name="unique_daily_attendance")]

    def clean(self):
        if self.date and self.date > timezone.localdate():
            raise ValidationError({"date": "Attendance cannot be recorded for a future date."})

    def __str__(self):
        return f"{self.employee} – {self.date}"


class LeaveRequest(models.Model):
    class Type(models.TextChoices):
        CASUAL = "casual", "Casual"
        SICK = "sick", "Sick"
        ANNUAL = "annual", "Annual"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="leaves")
    leave_type = models.CharField(max_length=10, choices=Type.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(max_length=500)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]
        constraints = [models.CheckConstraint(condition=models.Q(end_date__gte=models.F("start_date")), name="valid_leave_dates")]

    @property
    def days(self):
        return (self.end_date - self.start_date).days + 1

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date must be on or after start date."})
        if self.employee_id and self.start_date and self.end_date and self.status != self.Status.REJECTED:
            overlap = LeaveRequest.objects.filter(employee_id=self.employee_id,
                start_date__lte=self.end_date, end_date__gte=self.start_date).exclude(status=self.Status.REJECTED)
            if self.pk:
                overlap = overlap.exclude(pk=self.pk)
            if overlap.exists():
                raise ValidationError("This employee already has a pending or approved leave request for these dates.")

    def __str__(self):
        return f"{self.employee} – {self.start_date}"


class Payroll(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="payroll")
    month = models.DateField(help_text="Choose the first day of the salary month.")
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    paid = models.BooleanField(default=False)

    class Meta:
        ordering = ["-month", "employee__employee_id"]
        constraints = [
            models.UniqueConstraint(fields=["employee", "month"], name="unique_monthly_payroll"),
            models.CheckConstraint(condition=models.Q(deductions__lte=models.F("basic_salary") + models.F("allowances")), name="valid_net_pay"),
        ]

    @property
    def net_salary(self):
        return self.basic_salary + self.allowances - self.deductions

    def clean(self):
        if self.month and self.month.day != 1:
            raise ValidationError({"month": "Choose the first day of the month."})
        if all(v is not None for v in (self.basic_salary, self.allowances, self.deductions)):
            if self.net_salary < 0:
                raise ValidationError({"deductions": "Deductions cannot exceed total earnings."})

    def __str__(self):
        return f"{self.employee} – {self.month:%B %Y}"
