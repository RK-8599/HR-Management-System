"""Built-in roles. Each is a Django group, created after `migrate`.

A role's permissions are set only when the group has none, so changes an
administrator makes later are never overwritten.
"""
CRUD = ("view", "add", "change", "delete")


def _crud(*models):
    return [f"{action}_{model}" for model in models for action in CRUD]


HR_ADMIN = "HR Admin"
HR_OFFICER = "HR Officer"
PAYROLL_OFFICER = "Payroll Officer"
AUDITOR = "Auditor"

ROLES = {
    HR_ADMIN: _crud("employee", "department", "attendance", "leaverequest", "payroll", "holiday")
    + ["view_salary", "decide_leaverequest", "view_auditlog"],
    # Day-to-day people operations. Deliberately cannot see any pay data.
    HR_OFFICER: ["view_employee", "view_department", "view_holiday", "decide_leaverequest"]
    + _crud("attendance", "leaverequest"),
    PAYROLL_OFFICER: ["view_employee", "view_department", "view_salary", "view_holiday"] + _crud("payroll"),
    AUDITOR: ["view_employee", "view_department", "view_attendance", "view_leaverequest", "view_payroll",
              "view_salary", "view_holiday", "view_auditlog"],
}


def sync_roles(sender, using="default", **kwargs):
    from django.contrib.auth.models import Group, Permission
    for name, codenames in ROLES.items():
        group, _ = Group.objects.using(using).get_or_create(name=name)
        if not group.permissions.exists():
            group.permissions.set(Permission.objects.using(using).filter(
                content_type__app_label="core", codename__in=codenames))
