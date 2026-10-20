from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User, UserRole, SecurityClearance
from apps.audit.models import AuditLog, AuditAction


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                AuditLog.log_event(
                    user=user,
                    action=AuditAction.LOGIN,
                    entity_type='User',
                    entity_id=user.id,
                    entity_repr=f"Authentication Success: {user.username} ({user.get_role_display()})",
                    request=request
                )
                messages.success(request, f"Welcome back, {user.rank_or_title or user.get_full_name() or user.username} [{user.get_clearance_level_display()}].")
                next_url = request.GET.get('next') or request.POST.get('next') or 'dashboard'
                return redirect(next_url)
            else:
                messages.error(request, "Account is disabled. Contact Defense Security Officer.")
        else:
            AuditLog.log_event(
                user=None,
                action=AuditAction.LOGIN_FAILED,
                entity_type='User',
                entity_id=username,
                entity_repr=f"Authentication Failure attempt for username: {username}",
                request=request
            )
            messages.error(request, "Invalid CAC / Defense Username or Password.")

    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):
    user = request.user
    AuditLog.log_event(
        user=user,
        action=AuditAction.LOGOUT,
        entity_type='User',
        entity_id=user.id,
        entity_repr=f"Session termination for user: {user.username}",
        request=request
    )
    logout(request)
    messages.info(request, "You have been securely logged out.")
    return redirect('login')


@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone = request.POST.get('phone', user.phone)
        user.rank_or_title = request.POST.get('rank_or_title', user.rank_or_title)
        user.save()
        messages.success(request, "Defense profile credentials updated successfully.")
        return redirect('profile')

    recent_actions = AuditLog.objects.filter(user=user)[:10]
    return render(request, 'accounts/profile.html', {
        'profile_user': user,
        'recent_actions': recent_actions
    })
