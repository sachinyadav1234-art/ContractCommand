from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Notification


@login_required
def notifications_list_view(request):
    notifications = Notification.objects.filter(recipient=request.user)

    if request.method == 'POST' and 'mark_all_read' in request.POST:
        notifications.update(is_read=True)
        messages.success(request, "All notifications marked as read.")
        return redirect('notifications_list')

    return render(request, 'notifications/notifications_list.html', {
        'notifications': notifications
    })


@login_required
def notification_read_view(request, pk):
    notif = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notif.is_read = True
    notif.save(update_fields=['is_read'])
    if notif.link_url:
        return redirect(notif.link_url)
    return redirect('notifications_list')
