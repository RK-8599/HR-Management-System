"""India payroll: statutory compliance register and per-employee statutory setup."""
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from ..forms import PayrollProfileForm
from ..models import Employee, PayrollStatutory
from ..services_payroll import statutory_profile


def _month_from_request(request):
    raw = request.GET.get("month")
    if raw:
        try:
            year, month = (int(p) for p in raw.split("-")[:2])
            return date(year, month, 1)
        except (ValueError, TypeError):
            pass
    return timezone.localdate().replace(day=1)


@login_required
def compliance_register(request):
    """Statutory register for a month: PF, ESI, PT and TDS across employees."""
    if not request.user.has_perm("core.view_payroll"):
        raise PermissionDenied
    month = _month_from_request(request)
    rows = (PayrollStatutory.objects.filter(payroll__month=month)
            .select_related("payroll__employee").order_by("payroll__employee__employee_id"))
    totals = rows.aggregate(
        pf_ee=Sum("pf_employee"), pf_epf=Sum("pf_employer_epf"), pf_eps=Sum("pf_employer_eps"),
        esi_ee=Sum("esi_employee"), esi_er=Sum("esi_employer"),
        pt=Sum("professional_tax"), tds=Sum("tds"))
    pf_total = (totals["pf_ee"] or 0) + (totals["pf_epf"] or 0) + (totals["pf_eps"] or 0)
    return render(request, "core/payroll/compliance.html", {
        "section": "compliance", "month": month, "rows": rows, "totals": totals,
        "pf_total": pf_total})


@login_required
def statutory_profile_edit(request, pk):
    """Edit an employee's statutory payroll settings (PAN/UAN, regime, PT state…)."""
    if not request.user.has_perm("core.change_employee"):
        raise PermissionDenied
    employee = get_object_or_404(Employee, pk=pk)
    profile = statutory_profile(employee)
    form = PayrollProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Statutory settings saved for {employee.full_name}.")
        return redirect("employee_detail", pk=employee.pk)
    return render(request, "core/payroll/profile_form.html", {
        "section": "employees", "form": form, "employee": employee})
