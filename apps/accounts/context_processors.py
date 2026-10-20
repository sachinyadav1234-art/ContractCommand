from apps.notifications.models import Notification
from apps.accounts.models import UserRole


def defense_system_context(request):
    """Provides global defense UI branding and user alert metrics."""
    context = {
        'SYSTEM_NAME': 'ContractCommand',
        'SYSTEM_TAGLINE': 'Defense Contract & Procurement Management System',
        'SECURITY_BANNER': 'CUI // REL TO USA, FVEY // DEFENSE PROCUREMENT SENSITIVE',
        'unread_notifications_count': 0,
        'recent_notifications': [],
        'UserRole': UserRole,
    }

    if request.user.is_authenticated:
        try:
            unread = Notification.objects.filter(recipient=request.user, is_read=False)
            context['unread_notifications_count'] = unread.count()
            context['recent_notifications'] = Notification.objects.filter(recipient=request.user)[:5]
        except Exception:
            pass

    return context
