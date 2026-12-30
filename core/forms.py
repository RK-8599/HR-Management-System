from django import forms
from django.contrib.auth import get_user_model
from .models import Department, Employee, Attendance, LeaveRequest, Payroll


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field, forms.DateField):
                field.widget = forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs["rows"] = 4


class DepartmentForm(StyledModelForm):
    class Meta:
        model = Department
        fields = ["name", "description"]


class EmployeeForm(StyledModelForm):
    class Meta:
        model = Employee
        fields = ["employee_id", "first_name", "last_name", "email", "phone",
                  "department", "designation", "joined_on", "monthly_salary", "status", "user"]
        labels = {"user": "Employee login account (optional)", "monthly_salary": "Monthly salary (₹)"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["user"].queryset = get_user_model().objects.filter(is_staff=False, is_superuser=False)
        self.fields["user"].help_text = "Create a non-staff user in Django admin first, if employee self-service is needed."


class AttendanceForm(StyledModelForm):
    class Meta:
        model = Attendance
        fields = ["employee", "date", "status", "remarks"]


class LeaveForm(StyledModelForm):
    class Meta:
        model = LeaveRequest
        fields = ["employee", "leave_type", "start_date", "end_date", "reason"]


class EmployeeLeaveForm(LeaveForm):
    class Meta(LeaveForm.Meta):
        fields = ["leave_type", "start_date", "end_date", "reason"]

    def __init__(self, *args, employee, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.employee = employee

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("start_date") and cleaned.get("end_date"):
            overlap = LeaveRequest.objects.filter(employee=self.instance.employee,
                start_date__lte=cleaned["end_date"], end_date__gte=cleaned["start_date"]).exclude(status="rejected")
            if overlap.exists():
                raise forms.ValidationError("You already have a pending or approved leave request for these dates.")
        return cleaned


class PayrollForm(StyledModelForm):
    class Meta:
        model = Payroll
        fields = ["employee", "month", "basic_salary", "allowances", "deductions", "paid"]
        labels = {"basic_salary": "Basic salary (₹)", "allowances": "Allowances (₹)", "deductions": "Deductions (₹)"}
