"""Who may do what. Every object-level access decision lives here.

Role permissions come from Django groups (see roles.py). These functions add
the rules that depend on the record: ownership, reporting line, and the
separation of duties that stops people acting on their own records.
"""
from django.conf import settings
from django_otp import user_has_device

from .models import Employee

PRIVILEGED_PERMISSIONS = ("core.view_employee", "core.view_payroll", "core.view_leaverequest",
                          "core.view_attendance", "core.view_auditlog")


def is_privileged(user):
    """Can this account see other people's data through a role?"""
    return user.is_staff or user.is_superuser or any(user.has_perm(p) for p in PRIVILEGED_PERMISSIONS)


def needs_mfa(user):
    if user_has_device(user):
        return True
    return settings.MFA_REQUIRED and (is_privileged(user) or has_team(user))


def profile_for(user):
    return Employee.objects.filter(user=user, status=Employee.Status.ACTIVE).select_related("department", "manager").first()


def is_self(user, employee):
    return employee.user_id is not None and employee.user_id == user.pk


def is_manager_of(user, employee):
    return (employee.manager_id is not None and employee.manager.user_id == user.pk
            and employee.manager.status == Employee.Status.ACTIVE and not is_self(user, employee))


def has_team(user):
    return Employee.objects.filter(manager__user=user, manager__status=Employee.Status.ACTIVE).exists()


def can_view_employee(user, employee):
    if user.has_perm("core.view_employee"):
        return True
    if is_self(user, employee):
        return employee.status == Employee.Status.ACTIVE
    return is_manager_of(user, employee)


def can_view_salary(user, employee):
    return is_self(user, employee) or user.has_perm("core.view_salary")


def can_view_payroll(user, employee):
    return is_self(user, employee) or user.has_perm("core.view_payroll")


def can_edit_employee(user, employee):
    """Nobody edits their own HR record, except the system owner."""
    return user.has_perm("core.change_employee") and (user.is_superuser or not is_self(user, employee))


def can_decide_leave(user, leave):
    """The line manager or an authorised HR user, but never the requester."""
    if is_self(user, leave.employee):
        return False
    return user.has_perm("core.decide_leaverequest") or is_manager_of(user, leave.employee)


def can_process_payroll(user, employee):
    return user.has_perm("core.change_payroll") and not is_self(user, employee)


def can_view_document(user, document):
    if user.has_perm("core.view_employeedocument"):
        return True
    return document.visible_to_employee and is_self(user, document.employee)


def can_manage_documents(user, employee):
    return user.has_perm("core.add_employeedocument") and not is_self(user, employee)


def can_view_profile_section(user, employee, section):
    """Fine-grained profile tabs. section in {documents, checklists}."""
    if section == "documents":
        return user.has_perm("core.view_employeedocument") or is_self(user, employee)
    if section == "checklists":
        return user.has_perm("core.view_employeechecklist")
    return False


# --- Applicant tracking ---------------------------------------------------------

def can_manage_recruitment(user):
    return user.has_perm("core.manage_recruitment")


def is_hiring_manager(user, job):
    profile = profile_for(user)
    return profile is not None and job.hiring_manager_id == profile.pk


def can_view_job(user, job):
    return can_manage_recruitment(user) or user.has_perm("core.view_jobposting") or is_hiring_manager(user, job)


def can_view_application(user, application):
    return can_manage_recruitment(user) or is_hiring_manager(user, application.job)


def can_edit_application(user, application):
    """Move stages, hire, reject. Recruiters do this; a hiring manager may triage
    their own job's pipeline."""
    return can_manage_recruitment(user) or is_hiring_manager(user, application.job)


def can_give_feedback(user, interview):
    return (can_manage_recruitment(user) or interview.interviewer_id == user.pk
            or is_hiring_manager(user, interview.application.job))
