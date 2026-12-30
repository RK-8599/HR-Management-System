"""The tenant itself (Organization) and who belongs to it (Membership).

These are NOT tenant-owned: Organization is the tenant, and Membership is the
bridge the request middleware uses to resolve which tenant a user belongs to.
"""
from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models

slug_validator = RegexValidator(r"^[a-z0-9][a-z0-9-]{1,38}[a-z0-9]$",
                                "Use 3–40 lowercase letters, digits or hyphens.")


class Organization(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        SUSPENDED = "suspended", "Suspended"

    class Plan(models.TextChoices):
        FREE = "free", "Free"
        GROWTH = "growth", "Growth"
        ENTERPRISE = "enterprise", "Enterprise"

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=40, unique=True, validators=[slug_validator],
                            help_text="Workspace address, e.g. 'acme' → acme.peoplehub.app")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    plan = models.CharField(max_length=12, choices=Plan.choices, default=Plan.FREE)
    country = models.CharField(max_length=2, default="IN", help_text="ISO country code; drives payroll rules.")
    currency = models.CharField(max_length=3, default="INR")
    seats = models.PositiveIntegerField(default=25, help_text="Plan employee limit.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE

    def __str__(self):
        return self.name


class Membership(models.Model):
    """Which organization a user acts within. One per user (single-workspace)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="membership")
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="memberships")
    is_owner = models.BooleanField(default=False, help_text="Workspace owner (created it).")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["organization", "user"]

    def __str__(self):
        return f"{self.user} @ {self.organization}"
