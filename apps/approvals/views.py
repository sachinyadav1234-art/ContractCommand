from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ApprovalRequest, ApprovalStep, ApprovalStatus
from apps.accounts.models import UserRole
from apps.audit.models import AuditLog, AuditAction


@login_required
def approvals_list_view(request):
    user = request.user
    approvals = ApprovalRequest.objects.prefetch_related('steps').all()

    status_filter = request.GET.get('status', '')
    if status_filter:
        approvals = approvals.filter(status=status_filter)

    context = {
        'approvals': approvals,
        'status_filter': status_filter,
        'ApprovalStatus': ApprovalStatus,
    }
    return render(request, 'approvals/approvals_list.html', context)


@login_required
def approval_action_view(request, pk):
    approval = get_object_or_404(ApprovalRequest, pk=pk)
    user = request.user

    if request.method == 'POST':
        action = request.POST.get('action') # 'approve' or 'reject'
        comments = request.POST.get('comments', '').strip()

        if action == 'approve':
            approval.advance_or_complete(approving_user=user, comments=comments or "Approved by authorized officer.")
            AuditLog.log_event(
                user=user,
                action=AuditAction.APPROVE,
                entity_type='ApprovalRequest',
                entity_id=approval.id,
                entity_repr=f"Approval Request {approval.entity_identifier} advanced by {user.username} (Status: {approval.status})",
                changes={'action': 'approve', 'comments': comments},
                request=request
            )
            messages.success(request, f"Authorization granted for {approval.entity_identifier}. Current status: {approval.get_status_display()}.")
        elif action == 'reject':
            approval.reject(rejecting_user=user, comments=comments or "Disapproved.")
            AuditLog.log_event(
                user=user,
                action=AuditAction.REJECT,
                entity_type='ApprovalRequest',
                entity_id=approval.id,
                entity_repr=f"Approval Request {approval.entity_identifier} rejected by {user.username}",
                changes={'action': 'reject', 'comments': comments},
                request=request
            )
            messages.warning(request, f"Authorization rejected for {approval.entity_identifier}.")

    return redirect('approvals_list')
