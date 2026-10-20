import csv
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.db.models import Q
from django.utils import timezone

from .models import AuditLog, AuditAction
from apps.accounts.models import UserRole
from apps.accounts.permissions import role_required


@login_required
@role_required(UserRole.AUDITOR, UserRole.ADMIN)
def audit_logs_list_view(request):
    logs = AuditLog.objects.select_related('user').all()

    search_query = request.GET.get('q', '').strip()
    action_filter = request.GET.get('action', '')
    entity_filter = request.GET.get('entity', '')

    if search_query:
        logs = logs.filter(
            Q(username_cache__icontains=search_query) |
            Q(entity_type__icontains=search_query) |
            Q(entity_id__icontains=search_query) |
            Q(entity_repr__icontains=search_query) |
            Q(ip_address__icontains=search_query)
        )
    if action_filter:
        logs = logs.filter(action=action_filter)
    if entity_filter:
        logs = logs.filter(entity_type__icontains=entity_filter)

    context = {
        'logs': logs[:200], # Limit display for fast rendering
        'total_logs_count': logs.count(),
        'search_query': search_query,
        'action_filter': action_filter,
        'entity_filter': entity_filter,
        'AuditAction': AuditAction,
    }
    return render(request, 'audit/audit_logs_list.html', context)


@login_required
@role_required(UserRole.AUDITOR, UserRole.ADMIN)
def audit_export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="DCAA_Defense_Audit_Trail_{timezone.now():%Y%m%d_%H%M}.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Timestamp (UTC)', 'Action', 'Entity Type', 'Entity ID',
        'User', 'IP Address', 'Classification', 'SHA-256 Hash', 'Event Description'
    ])

    for log in AuditLog.objects.all()[:2000]:
        writer.writerow([
            log.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            log.get_action_display(),
            log.entity_type,
            log.entity_id,
            log.username_cache,
            log.ip_address or 'Internal',
            log.classification,
            log.sha256_hash,
            log.entity_repr
        ])

    return response
