from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'get_full_name', 'role', 'clearance_level', 'agency_or_branch', 'vendor', 'is_staff')
    list_filter = ('role', 'clearance_level', 'is_staff', 'is_active', 'agency_or_branch')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'agency_or_branch', 'badge_number')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Defense Profile & Security', {
            'fields': ('role', 'rank_or_title', 'clearance_level', 'agency_or_branch', 'vendor', 'phone', 'badge_number', 'is_mfa_enabled'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Defense Profile & Security', {
            'fields': ('role', 'rank_or_title', 'clearance_level', 'agency_or_branch', 'vendor'),
        }),
    )
