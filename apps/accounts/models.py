from django.contrib.auth.models import AbstractUser
from django.db import models


class SecurityClearance(models.TextChoices):
    UNCLASSIFIED = 'UNCLASSIFIED', 'Unclassified'
    CONFIDENTIAL = 'CONFIDENTIAL', 'Confidential'
    SECRET = 'SECRET', 'Secret'
    TOP_SECRET = 'TOP_SECRET', 'Top Secret'
    TOP_SECRET_SCI = 'TOP_SECRET_SCI', 'Top Secret / SCI'


class UserRole(models.TextChoices):
    ADMIN = 'ADMIN', 'System Administrator'
    PROCUREMENT_MANAGER = 'PROCUREMENT_MANAGER', 'Procurement Manager'
    CONTRACT_MANAGER = 'CONTRACT_MANAGER', 'Contract Manager'
    FINANCE_OFFICER = 'FINANCE_OFFICER', 'Finance Officer'
    AUDITOR = 'AUDITOR', 'Compliance Auditor'
    VENDOR = 'VENDOR', 'Vendor Representative'


class User(AbstractUser):
    role = models.CharField(
        max_length=30,
        choices=UserRole.choices,
        default=UserRole.CONTRACT_MANAGER,
        help_text="Primary role defining system access privileges."
    )
    phone = models.CharField(max_length=30, blank=True, help_text="Official contact phone number")
    rank_or_title = models.CharField(
        max_length=120,
        blank=True,
        help_text="Military rank or civilian title (e.g., GS-14 Contracting Officer, LTC, VP Defense Solutions)"
    )
    clearance_level = models.CharField(
        max_length=30,
        choices=SecurityClearance.choices,
        default=SecurityClearance.UNCLASSIFIED,
        help_text="Active government personnel security clearance level."
    )
    agency_or_branch = models.CharField(
        max_length=150,
        blank=True,
        default="Defense Contract Management Agency (DCMA)",
        help_text="Military branch, defense agency, or command (e.g. NAVAIR, AFMC, DLA, Army Contracting Command)"
    )
    vendor = models.ForeignKey(
        'vendors.Vendor',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='representatives',
        help_text="Associated vendor entity for VENDOR role accounts"
    )
    badge_number = models.CharField(max_length=50, blank=True, help_text="Defense DoD ID / CAC / Badge number")
    is_mfa_enabled = models.BooleanField(default=True, help_text="Multi-factor authentication status")

    class Meta:
        db_table = 'defense_users'
        verbose_name = 'Defense User'
        verbose_name_plural = 'Defense Users'
        ordering = ['username']

    def __str__(self):
        title_str = f" ({self.rank_or_title})" if self.rank_or_title else ""
        return f"{self.get_full_name() or self.username}{title_str} - [{self.get_role_display()}]"

    @property
    def is_admin_role(self):
        return self.role == UserRole.ADMIN or self.is_superuser

    @property
    def is_procurement_manager(self):
        return self.role == UserRole.PROCUREMENT_MANAGER or self.is_admin_role

    @property
    def is_contract_manager(self):
        return self.role == UserRole.CONTRACT_MANAGER or self.is_admin_role

    @property
    def is_finance_officer(self):
        return self.role == UserRole.FINANCE_OFFICER or self.is_admin_role

    @property
    def is_auditor(self):
        return self.role == UserRole.AUDITOR or self.is_admin_role

    @property
    def is_vendor_rep(self):
        return self.role == UserRole.VENDOR
