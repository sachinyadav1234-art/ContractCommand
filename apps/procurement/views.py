from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone

from .models import (
    ProcurementPlan, PurchaseRequisition, RequisitionItem,
    Solicitation, BidProposal, RequisitionStatus, RequisitionPriority,
    SolicitationStatus, SolicitationType
)
from apps.accounts.models import UserRole
from apps.approvals.models import ApprovalRequest, ApprovalStep, ApprovalStatus, ApprovalEntityType
from apps.audit.models import AuditLog, AuditAction


@login_required
def procurement_plans_view(request):
    plans = ProcurementPlan.objects.select_related('created_by').all()
    return render(request, 'procurement/plans_list.html', {'plans': plans})


@login_required
def requisitions_list_view(request):
    requisitions = PurchaseRequisition.objects.select_related('requestor', 'plan').all()

    search_query = request.GET.get('q', '').strip()
    priority_filter = request.GET.get('priority', '')
    status_filter = request.GET.get('status', '')

    if search_query:
        requisitions = requisitions.filter(
            Q(requisition_number__icontains=search_query) |
            Q(title__icontains=search_query) |
            Q(department_or_unit__icontains=search_query)
        )
    if priority_filter:
        requisitions = requisitions.filter(priority=priority_filter)
    if status_filter:
        requisitions = requisitions.filter(status=status_filter)

    context = {
        'requisitions': requisitions,
        'search_query': search_query,
        'priority_filter': priority_filter,
        'status_filter': status_filter,
        'RequisitionPriority': RequisitionPriority,
        'RequisitionStatus': RequisitionStatus,
    }
    return render(request, 'procurement/requisitions_list.html', context)


@login_required
def requisition_detail_view(request, pk):
    requisition = get_object_or_404(PurchaseRequisition.objects.select_related('requestor', 'plan'), pk=pk)
    items = requisition.items.all()
    approvals = ApprovalRequest.objects.filter(entity_type='REQUISITION', entity_id=requisition.id)

    # Trigger multi-level approval flow
    if request.method == 'POST' and 'submit_for_approval' in request.POST:
        if requisition.status == RequisitionStatus.DRAFT:
            requisition.status = RequisitionStatus.PENDING_APPROVAL
            requisition.save(update_fields=['status'])

            app_req = ApprovalRequest.objects.create(
                entity_type=ApprovalEntityType.REQUISITION,
                entity_id=requisition.id,
                entity_identifier=requisition.requisition_number,
                title=f"Requisition Approval: {requisition.title}",
                urgency='URGENT' if requisition.priority == 'URGENT' else 'ROUTINE',
                current_step=1,
                total_steps=2,
                requested_by=request.user,
                status=ApprovalStatus.PENDING
            )
            ApprovalStep.objects.create(
                request=app_req,
                step_number=1,
                step_name="Procurement Technical Validation",
                required_role='PROCUREMENT_MANAGER'
            )
            ApprovalStep.objects.create(
                request=app_req,
                step_number=2,
                step_name="Comptroller & Fund Certification",
                required_role='FINANCE_OFFICER'
            )

            AuditLog.log_event(
                user=request.user,
                action=AuditAction.APPROVE,
                entity_type='PurchaseRequisition',
                entity_id=requisition.id,
                entity_repr=f"Requisition {requisition.requisition_number} submitted to 2-stage approval workflow",
                request=request
            )
            messages.success(request, f"Requisition {requisition.requisition_number} submitted for 2-stage authorization workflow.")
            return redirect('requisition_detail', pk=pk)

    context = {
        'requisition': requisition,
        'items': items,
        'approvals': approvals,
    }
    return render(request, 'procurement/requisition_detail.html', context)


@login_required
def requisition_create_view(request):
    plans = ProcurementPlan.objects.filter(status='ACTIVE')

    if request.method == 'POST':
        req_number = request.POST.get('requisition_number', '').strip().upper()
        title = request.POST.get('title', '').strip()
        dept = request.POST.get('department_or_unit', '').strip()
        priority = request.POST.get('priority', 'ROUTINE')
        delivery_date = request.POST.get('required_delivery_date')
        if not delivery_date:
            from datetime import date, timedelta
            delivery_date = (date.today() + timedelta(days=90)).isoformat()
        accounting_code = request.POST.get('accounting_code', '').strip()
        justification = request.POST.get('justification', '').strip()
        plan_id = request.POST.get('plan')

        req = PurchaseRequisition.objects.create(
            requisition_number=req_number,
            title=title,
            department_or_unit=dept,
            priority=priority,
            required_delivery_date=delivery_date,
            accounting_code=accounting_code,
            justification=justification,
            requestor=request.user,
            plan_id=plan_id if plan_id else None,
            status=RequisitionStatus.DRAFT
        )

        # Create line items
        descriptions = request.POST.getlist('item_description')
        quantities = request.POST.getlist('item_quantity')
        prices = request.POST.getlist('item_price')
        part_nums = request.POST.getlist('item_part_number')

        for i in range(len(descriptions)):
            if descriptions[i].strip():
                qty = Decimal(quantities[i] or '1')
                unit_price = Decimal(prices[i] or '0')
                RequisitionItem.objects.create(
                    requisition=req,
                    item_number=i + 1,
                    description=descriptions[i].strip(),
                    part_number=part_nums[i].strip() if i < len(part_nums) else '',
                    quantity=qty,
                    estimated_unit_price=unit_price,
                    estimated_total=qty * unit_price
                )

        req.recalculate_estimated_cost()

        AuditLog.log_event(
            user=request.user,
            action=AuditAction.CREATE,
            entity_type='PurchaseRequisition',
            entity_id=req.id,
            entity_repr=f"Requisition {req.requisition_number} created (${req.estimated_cost:,.2f})",
            request=request
        )

        messages.success(request, f"Requisition {req.requisition_number} successfully drafted with line items.")
        return redirect('requisition_detail', pk=req.pk)

    context = {
        'plans': plans,
        'RequisitionPriority': RequisitionPriority,
    }
    return render(request, 'procurement/requisition_create.html', context)


@login_required
def solicitations_list_view(request):
    solicitations = Solicitation.objects.select_related('contracting_officer').all()

    search_query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    type_filter = request.GET.get('type', '')

    if search_query:
        solicitations = solicitations.filter(
            Q(solicitation_number__icontains=search_query) |
            Q(title__icontains=search_query) |
            Q(naics_code__icontains=search_query)
        )
    if status_filter:
        solicitations = solicitations.filter(status=status_filter)
    if type_filter:
        solicitations = solicitations.filter(solicitation_type=type_filter)

    context = {
        'solicitations': solicitations,
        'search_query': search_query,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'SolicitationStatus': SolicitationStatus,
        'SolicitationType': SolicitationType,
    }
    return render(request, 'procurement/solicitations_list.html', context)


@login_required
def solicitation_detail_view(request, pk):
    user = request.user
    solicitation = get_object_or_404(Solicitation.objects.select_related('contracting_officer', 'requisition'), pk=pk)

    if user.role == UserRole.VENDOR and user.vendor:
        proposals = solicitation.proposals.filter(vendor=user.vendor)
    else:
        proposals = solicitation.proposals.select_related('vendor').all()

    context = {
        'solicitation': solicitation,
        'proposals': proposals,
    }
    return render(request, 'procurement/solicitation_detail.html', context)


@login_required
def submit_bid_proposal_view(request, pk):
    solicitation = get_object_or_404(Solicitation, pk=pk)
    user = request.user

    if user.role != UserRole.VENDOR or not user.vendor:
        messages.error(request, "Only registered defense vendor representatives may submit bid proposals.")
        return redirect('solicitation_detail', pk=pk)

    if request.method == 'POST':
        proposal_ref = request.POST.get('proposal_reference', '').strip().upper()
        amount = Decimal(request.POST.get('proposed_amount', '0') or '0')
        tech_summary = request.POST.get('technical_proposal_summary', '').strip()
        compliance = request.POST.get('compliance_certification') == 'on'

        proposal = BidProposal.objects.create(
            solicitation=solicitation,
            vendor=user.vendor,
            proposal_reference=proposal_ref,
            proposed_amount=amount,
            technical_proposal_summary=tech_summary,
            compliance_certification=compliance,
            status='SUBMITTED'
        )

        AuditLog.log_event(
            user=user,
            action=AuditAction.CREATE,
            entity_type='BidProposal',
            entity_id=proposal.id,
            entity_repr=f"Bid Proposal {proposal_ref} submitted by {user.vendor.cage_code} for RFP {solicitation.solicitation_number}",
            changes={'amount': str(amount)},
            request=request
        )

        messages.success(request, f"Bid Proposal {proposal_ref} submitted successfully for solicitation {solicitation.solicitation_number}.")
        return redirect('solicitation_detail', pk=pk)

    return render(request, 'procurement/proposal_submit.html', {'solicitation': solicitation})
