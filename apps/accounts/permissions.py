from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.contrib import messages
from rest_framework import permissions
from .models import UserRole


def role_required(*allowed_roles):
    """
    Decorator for views that checks whether a user has one of the allowed roles.
    Admins / superusers are always permitted.
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.is_superuser or request.user.role == UserRole.ADMIN or request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, "Access Denied: You do not possess the required security role or clearance to access this resource.")
            raise PermissionDenied("Insufficient defense system privileges.")
        return _wrapped_view
    return decorator


class IsAdminUserRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (request.user.role == UserRole.ADMIN or request.user.is_superuser))


class IsProcurementOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (
            request.user.role in (UserRole.ADMIN, UserRole.PROCUREMENT_MANAGER) or request.user.is_superuser
        ))


class IsContractManagerOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (
            request.user.role in (UserRole.ADMIN, UserRole.CONTRACT_MANAGER) or request.user.is_superuser
        ))


class IsFinanceOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (
            request.user.role in (UserRole.ADMIN, UserRole.FINANCE_OFFICER) or request.user.is_superuser
        ))


class IsAuditorOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (
            request.user.role in (UserRole.ADMIN, UserRole.AUDITOR) or request.user.is_superuser
        ))


class IsVendorOrInternal(permissions.BasePermission):
    """Allows vendors to view/update their own records and internal defense personnel to access all."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser or request.user.role != UserRole.VENDOR:
            return True
        if hasattr(obj, 'vendor'):
            return obj.vendor == request.user.vendor
        if hasattr(obj, 'legal_name'): # Vendor model itself
            return obj == request.user.vendor
        return False
