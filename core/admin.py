from django.contrib import admin
from .models import Department, Employee, Attendance, LeaveRequest, Payroll

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    search_fields = ["name"]

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ["employee_id", "full_name", "department", "designation", "status"]
    list_filter = ["department", "status"]
    search_fields = ["employee_id", "first_name", "last_name", "email"]

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ["employee", "date", "status"]
    list_filter = ["date", "status"]

@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ["employee", "leave_type", "start_date", "end_date", "status"]
    list_filter = ["status", "leave_type"]

@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = ["employee", "month", "net_salary", "paid"]
    list_filter = ["month", "paid"]
