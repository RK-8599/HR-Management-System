from django import forms
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone

from .models import Attendance, Department, Employee, Holiday, LeaveRequest, Payroll


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field, forms.DateField):
                field.widget = forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})
            if isinstance(field, forms.TimeField):
                field.widget = forms.TimeInput(format="%H:%M", attrs={"type": "time"})
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs["rows"] = 4


class DepartmentForm(StyledModelForm):
    class Meta:
        model = Department
        fields = ["name", "description"]


class HolidayForm(StyledModelForm):
    class Meta:
        model = Holiday
        fields = ["date", "name"]


class EmployeeForm(StyledModelForm):
    class Meta:
        model = Employee
        fields = ["employee_id", "first_name", "last_name", "email", "phone", "department", "designation",
                  "manager", "joined_on", "monthly_salary", "status", "left_on", "user"]
        labels = {"user": "Login account", "monthly_salary": "Monthly salary (₹)"}
        help_texts = {
            "user": "Leave empty and use “Invite to PeopleHub” on the profile page to create one.",
            "left_on": "Required when the status is Inactive.",
            "manager": "Can view this employee's attendance and decide their leave.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Always include the account already linked, whatever its role, so that
        # saving an unrelated change can never drop the link.
        self.fields["user"].queryset = get_user_model().objects.filter(
            Q(employee_profile=None, is_superuser=False, is_active=True) | Q(pk=self.instance.user_id))
        self.fields["manager"].queryset = Employee.objects.filter(
            Q(status=Employee.Status.ACTIVE) | Q(pk=self.instance.manager_id)).exclude(pk=self.instance.pk)

    def clean_employee_id(self):
        return self.cleaned_data["employee_id"].strip().upper()

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()


class AttendanceForm(StyledModelForm):
    class Meta:
        model = Attendance
        fields = ["employee", "date", "status", "check_in", "check_out", "remarks"]


class LeaveForm(StyledModelForm):
    class Meta:
        model = LeaveRequest
        fields = ["employee", "leave_type", "start_date", "end_date", "reason"]


class EmployeeLeaveForm(LeaveForm):
    class Meta(LeaveForm.Meta):
        fields = ["leave_type", "start_date", "end_date", "reason"]

    def __init__(self, *args, employee, **kwargs):
        super().__init__(*args, **kwargs)
        # Set before validation, so the model's own rules see the employee.
        self.instance.employee = employee


class PayrollForm(StyledModelForm):
    class Meta:
        model = Payroll
        fields = ["employee", "month", "basic_salary", "allowances", "deductions"]
        labels = {"basic_salary": "Basic salary (₹)", "allowances": "Allowances (₹)", "deductions": "Deductions (₹)"}


class PayrollMonthForm(forms.Form):
    month = forms.DateField(widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
                            help_text="Any day in the salary month.")

    def clean_month(self):
        month = self.cleaned_data["month"].replace(day=1)
        if month > timezone.localdate():
            raise forms.ValidationError("Payroll cannot be processed for a future month.")
        return month


class MFACodeForm(forms.Form):
    code = forms.CharField(label="Authentication code", max_length=16, strip=True, widget=forms.TextInput(
        attrs={"autocomplete": "one-time-code", "autofocus": True}))
