import csv
from datetime import date
from functools import wraps
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Sum, Q, ProtectedError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Department, Employee, Attendance, LeaveRequest, Payroll
from .forms import DepartmentForm, EmployeeForm, AttendanceForm, LeaveForm, EmployeeLeaveForm, PayrollForm


def hr_required(view):
    """Only staff accounts may access HR administration."""
    @login_required
    @wraps(view)
    def checked(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return checked


def employee_profile(user):
    return get_object_or_404(Employee, user=user, status=Employee.Status.ACTIVE)


def money(amount):
    return f"₹{amount:,.2f}"


@login_required
def dashboard(request):
    if not request.user.is_staff:
        return redirect("portal")
    today = timezone.localdate()
    month = today.replace(day=1)
    active = Employee.objects.filter(status="active")
    departments = Department.objects.annotate(total=Count("employees", filter=Q(employees__status="active")))
    total = active.count()
    distribution = [{"name": d.name, "count": d.total, "width": round(d.total / total * 100) if total else 0}
                    for d in departments]
    payroll = Payroll.objects.filter(month=month).aggregate(
        basic=Sum("basic_salary"), allowances=Sum("allowances"), deductions=Sum("deductions"))
    monthly_total = (payroll["basic"] or Decimal(0)) + (payroll["allowances"] or Decimal(0)) - (payroll["deductions"] or Decimal(0))
    return render(request, "core/dashboard.html", {
        "today": today, "total": total, "departments": departments.count(),
        "present": Attendance.objects.filter(date=today, status="present").count(),
        "pending": LeaveRequest.objects.filter(status="pending").count(),
        "payroll_total": money(monthly_total), "distribution": distribution,
        "recent": LeaveRequest.objects.select_related("employee")[:5],
        "employees": active.select_related("department").order_by("-joined_on", "-pk")[:4],
        "section": "dashboard",
    })


CONFIG = {
    "employees": {"model": Employee, "form": EmployeeForm, "title": "Employees", "singular": "employee",
        "description": "Manage your workforce and employee profiles.",
        "columns": ["Employee", "Department", "Designation", "Email", "Status"],
        "search": ["employee_id", "first_name", "last_name", "email", "designation", "department__name"],
        "filters": Employee.Status.choices, "filter_field": "status"},
    "departments": {"model": Department, "form": DepartmentForm, "title": "Departments", "singular": "department",
        "description": "Organize teams and departments.", "columns": ["Department", "Description", "Employees"],
        "search": ["name", "description"]},
    "attendance": {"model": Attendance, "form": AttendanceForm, "title": "Attendance", "singular": "attendance record",
        "description": "Track daily attendance and working status.", "columns": ["Employee", "Date", "Status", "Remarks"],
        "search": ["employee__employee_id", "employee__first_name", "employee__last_name"],
        "filters": Attendance.Status.choices, "filter_field": "status"},
    "leaves": {"model": LeaveRequest, "form": LeaveForm, "title": "Leave requests", "singular": "leave request",
        "description": "Review, approve and reject employee leave requests.",
        "columns": ["Employee", "Type", "Period", "Days", "Reason", "Status"],
        "search": ["employee__employee_id", "employee__first_name", "employee__last_name", "reason"],
        "filters": LeaveRequest.Status.choices, "filter_field": "status"},
    "payroll": {"model": Payroll, "form": PayrollForm, "title": "Payroll", "singular": "payroll record",
        "description": "Record monthly salary, allowances, deductions and payment status.",
        "columns": ["Employee", "Month", "Basic", "Allowances", "Deductions", "Net pay", "Status"],
        "search": ["employee__employee_id", "employee__first_name", "employee__last_name"],
        "filters": [("paid", "Paid"), ("unpaid", "Unpaid")], "filter_field": "paid"},
}


def config(section):
    if section not in CONFIG:
        from django.http import Http404
        raise Http404
    return CONFIG[section]


def data_for(request, section):
    c = config(section)
    qs = c["model"].objects.all()
    if section == "employees":
        qs = qs.select_related("department")
    elif section == "departments":
        qs = qs.annotate(employee_count=Count("employees")).order_by("name")
    else:
        qs = qs.select_related("employee")
    query = request.GET.get("q", "").strip()[:100]
    if query:
        condition = Q()
        for field in c["search"]:
            condition |= Q(**{field + "__icontains": query})
        qs = qs.filter(condition)
    status = request.GET.get("status", "")
    if status in dict(c.get("filters", [])):
        value = status == "paid" if section == "payroll" else status
        qs = qs.filter(**{c["filter_field"]: value})
    return qs


def cell(value, badge=None, secondary=None, link=None):
    return {"value": value, "badge": badge, "secondary": secondary, "link": link}


def row_for(section, obj):
    if section == "employees":
        cells = [cell(obj.full_name, secondary=obj.employee_id, link=reverse("employee_detail", args=[obj.pk])),
                 cell(obj.department.name), cell(obj.designation), cell(obj.email), cell(obj.get_status_display(), obj.status)]
    elif section == "departments":
        cells = [cell(obj.name), cell(obj.description or "—"), cell(obj.employee_count)]
    else:
        name = cell(obj.employee.full_name, secondary=obj.employee.employee_id,
                    link=reverse("employee_detail", args=[obj.employee_id]))
        if section == "attendance":
            cells = [name, cell(obj.date.strftime("%d %b %Y")), cell(obj.get_status_display(), obj.status), cell(obj.remarks or "—")]
        elif section == "leaves":
            cells = [name, cell(obj.get_leave_type_display()),
                     cell(f"{obj.start_date:%d %b %Y} – {obj.end_date:%d %b %Y}"), cell(obj.days),
                     cell(obj.reason), cell(obj.get_status_display(), obj.status)]
        else:
            cells = [name, cell(obj.month.strftime("%B %Y")), cell(money(obj.basic_salary)),
                     cell(money(obj.allowances)), cell(money(obj.deductions)), cell(money(obj.net_salary)),
                     cell("Paid" if obj.paid else "Unpaid", "paid" if obj.paid else "pending")]
    return {"pk": obj.pk, "cells": cells, "pending": section == "leaves" and obj.status == "pending"}


@hr_required
def records(request, section):
    c = config(section)
    qs = data_for(request, section)
    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "core/records.html", {
        "section": section, "conf": c, "rows": [row_for(section, obj) for obj in page],
        "page": page, "query": request.GET.get("q", ""), "status": request.GET.get("status", ""),
        "params": params.urlencode(),
    })


def csv_value(value):
    # Prevent spreadsheet formula execution when exported text is opened.
    value = str(value)
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


@hr_required
def export_records(request, section):
    c = config(section)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{section}.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(c["columns"])
    for obj in data_for(request, section).iterator():
        row = row_for(section, obj)
        writer.writerow([csv_value(x["value"] + " (" + x["secondary"] + ")" if x["secondary"] else x["value"]) for x in row["cells"]])
    return response


@hr_required
def edit_record(request, section, pk=None):
    c = config(section)
    instance = get_object_or_404(c["model"], pk=pk) if pk else None
    if section == "leaves" and instance and instance.status != "pending":
        messages.error(request, "Only pending leave requests can be edited.")
        return redirect("records", section=section)
    initial = {"month": timezone.localdate().replace(day=1)} if section == "payroll" and not instance else {}
    form = c["form"](request.POST or None, instance=instance, initial=initial)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{c['singular'].capitalize()} {'updated' if instance else 'added'} successfully.")
        return redirect("records", section=section)
    return render(request, "core/form.html", {
        "form": form, "section": section, "title": ("Edit " if instance else "Add ") + c["singular"],
        "cancel_url": reverse("records", args=[section]), "employee_salaries": (
            {str(e.pk): str(e.monthly_salary) for e in Employee.objects.all()} if section == "payroll" else {})
    })


@hr_required
def delete_record(request, section, pk):
    c = config(section)
    obj = get_object_or_404(c["model"], pk=pk)
    if request.method == "POST":
        try:
            obj.delete()
        except ProtectedError:
            messages.error(request, "This department still contains employees. Reassign them before deleting it.")
        else:
            messages.success(request, f"{c['singular'].capitalize()} deleted.")
        return redirect("records", section=section)
    return render(request, "core/delete.html", {"section": section, "obj": obj,
        "title": f"Delete {c['singular']}", "cancel_url": reverse("records", args=[section]),
        "warning": "Associated attendance, leave and payroll records will also be deleted." if section == "employees" else ""})


@hr_required
@require_POST
def decide_leave(request, pk, decision):
    if decision not in ("approved", "rejected"):
        raise PermissionDenied
    updated = LeaveRequest.objects.filter(pk=pk, status="pending").update(status=decision)
    if updated:
        messages.success(request, "Leave request " + decision + ".")
    else:
        messages.error(request, "This request has already been reviewed or no longer exists.")
    return redirect("records", section="leaves")


@login_required
def employee_detail(request, pk):
    employee = get_object_or_404(Employee.objects.select_related("department"), pk=pk)
    if not request.user.is_staff and (employee.user_id != request.user.pk or employee.status != "active"):
        raise PermissionDenied
    return render(request, "core/detail.html", {"employee": employee,
        "attendance": employee.attendance.all()[:10], "leaves": employee.leaves.all()[:10],
        "payroll": employee.payroll.all()[:10], "section": "employees" if request.user.is_staff else "portal"})


@login_required
def portal(request):
    if request.user.is_staff:
        return redirect("dashboard")
    employee = employee_profile(request.user)
    return employee_detail(request, employee.pk)


@login_required
def apply_leave(request):
    if request.user.is_staff:
        return redirect("edit_record", section="leaves")
    employee = employee_profile(request.user)
    form = EmployeeLeaveForm(request.POST or None, employee=employee)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Leave request submitted for HR review.")
        return redirect("portal")
    return render(request, "core/form.html", {"form": form, "title": "Request leave", "section": "portal",
        "cancel_url": reverse("portal")})
