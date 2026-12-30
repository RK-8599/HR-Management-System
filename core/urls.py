from django.urls import path, re_path

from .views import dashboard, mfa, portal, records

urlpatterns = [
    path("", dashboard.dashboard, name="dashboard"),
    path("healthz/", dashboard.healthz, name="healthz"),
    path("readyz/", dashboard.readyz, name="readyz"),

    path("portal/", portal.portal, name="portal"),
    path("portal/request-leave/", portal.apply_leave, name="apply_leave"),
    re_path(r"^portal/check-(?P<direction>in|out)/$", portal.clock, name="clock"),
    path("team/", portal.team, name="team"),
    path("employees/<int:pk>/profile/", portal.employee_detail, name="employee_detail"),
    path("employees/<int:pk>/invite/", portal.invite, name="invite"),
    path("payroll/<int:pk>/payslip/", portal.payslip, name="payslip"),

    path("security/", mfa.status, name="mfa_status"),
    path("security/verify/", mfa.verify, name="mfa_verify"),
    path("security/setup/", mfa.setup, name="mfa_setup"),
    path("security/disable/", mfa.disable, name="mfa_disable"),

    path("leaves/<int:pk>/decision/<str:decision>/", records.decide_leave, name="decide_leave"),
    path("leaves/<int:pk>/cancel/", records.cancel_leave, name="cancel_leave"),
    path("payroll/run/", records.payroll_run, name="payroll_run"),
    path("payroll/<int:pk>/pay/", records.pay_record, name="pay_record"),

    path("records/<str:section>/", records.records, name="records"),
    path("records/<str:section>/export/", records.export_records, name="export_records"),
    path("records/<str:section>/add/", records.edit_record, name="edit_record"),
    path("records/<str:section>/<int:pk>/edit/", records.edit_record, name="edit_record"),
    path("records/<str:section>/<int:pk>/delete/", records.delete_record, name="delete_record"),
]
