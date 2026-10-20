from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum

from .models import Contract, ContractLineItem, ContractAmendment, ContractMilestone, ContractStatus, ContractType
from apps.vendors.models import Vendor
from apps.accounts.models import User, UserRole
from apps.accounts.permissions import role_required
from apps.audit.models import AuditLog, AuditAction


@login_required
def contract_list_view(request):
    user = request.user
    contracts = Contract.objects.select_related('vendor', 'contracting_officer')

    if user.role == UserRole.VENDOR and user.vendor:
        contracts = contracts.filter(vendor=user.vendor)

    # Search & Filters
    search_query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    type_filter = request.GET.get('type', '')
    clearance_filter = request.GET.get('clearance', '')

    if search_query:
        contracts = contracts.filter(
            Q(contract_number__icontains=search_query) |
            Q(title__icontains=search_query) |
            Q(vendor__legal_name__icontains=search_query) |
            Q(vendor__cage_code__icontains=search_query)
        )
    if status_filter:
        contracts = contracts.filter(status=status_filter)
    if type_filter:
        contracts = contracts.filter(contract_type=type_filter)
    if clearance_filter:
        contracts = contracts.filter(security_classification=clearance_filter)

    total_value = contracts.aggregate(s=Sum('total_contract_value'))['s'] or Decimal('0.00')
    total_obligated = contracts.aggregate(s=Sum('obligated_amount'))['s'] or Decimal('0.00')

    context = {
        'contracts': contracts,
        'search_query': search_query,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'clearance_filter': clearance_filter,
        'ContractStatus': ContractStatus,
        'ContractType': ContractType,
        'total_value': total_value,
        'total_obligated': total_obligated,
    }
    return render(request, 'contracts/contract_list.html', context)


@login_required
def contract_detail_view(request, pk):
    user = request.user
    contract = get_object_or_404(Contract.objects.select_related('vendor', 'contracting_officer', 'program_manager'), pk=pk)

    # Check vendor authorization
    if user.role == UserRole.VENDOR and contract.vendor != user.vendor:
        messages.error(request, "Unauthorized access to defense contract.")
        return redirect('contracts_list')

    clins = contract.clins.all()
    amendments = contract.amendments.all()
    milestones = contract.milestones.all()
    purchase_orders = contract.purchase_orders.all()
    invoices = contract.invoices.all()

    # Handle quick status transition
    if request.method == 'POST' and 'update_status' in request.POST:
        if not (user.is_superuser or user.role in (UserRole.ADMIN, UserRole.CONTRACT_MANAGER)):
            messages.error(request, "Permission denied: Only Contracting Officers may update contract lifecycle state.")
            return redirect('contract_detail', pk=pk)

        new_status = request.POST.get('new_status')
        if new_status in ContractStatus.values:
            old_status = contract.status
            contract.status = new_status
            contract.save(update_fields=['status'])
            AuditLog.log_event(
                user=user,
                action=AuditAction.STATUS_CHANGE,
                entity_type='Contract',
                entity_id=contract.id,
                entity_repr=f"Contract {contract.contract_number} status updated to {new_status}",
                changes={'old_status': old_status, 'new_status': new_status},
                request=request
            )
            messages.success(request, f"Contract status updated to {contract.get_status_display()}.")
            return redirect('contract_detail', pk=pk)

    context = {
        'contract': contract,
        'clins': clins,
        'amendments': amendments,
        'milestones': milestones,
        'purchase_orders': purchase_orders,
        'invoices': invoices,
        'ContractStatus': ContractStatus,
    }
    return render(request, 'contracts/contract_detail.html', context)


@login_required
@role_required(UserRole.CONTRACT_MANAGER, UserRole.PROCUREMENT_MANAGER)
def contract_create_view(request):
    vendors = Vendor.objects.filter(status='ACTIVE_CLEARED')
    officers = User.objects.filter(role__in=[UserRole.CONTRACT_MANAGER, UserRole.ADMIN])

    if request.method == 'POST':
        contract_number = request.POST.get('contract_number', '').strip().upper()
        title = request.POST.get('title', '').strip()
        contract_type = request.POST.get('contract_type', 'FFP')
        vendor_id = request.POST.get('vendor')
        total_value = Decimal(request.POST.get('total_contract_value', '0') or '0')
        obligated = Decimal(request.POST.get('obligated_amount', '0') or '0')
        effective_date = request.POST.get('effective_date')
        completion_date = request.POST.get('target_completion_date')
        if not effective_date:
            from datetime import date
            effective_date = date.today().isoformat()
        if not completion_date:
            from datetime import date, timedelta
            completion_date = (date.today() + timedelta(days=365)).isoformat()
        security_level = request.POST.get('security_classification', 'UNCLASSIFIED')
        special_provisions = request.POST.get('special_provisions', '')

        vendor = get_object_or_404(Vendor, pk=vendor_id)
        contract = Contract.objects.create(
            contract_number=contract_number,
            title=title,
            contract_type=contract_type,
            vendor=vendor,
            contracting_officer=request.user,
            total_contract_value=total_value,
            obligated_amount=obligated,
            effective_date=effective_date,
            target_completion_date=completion_date,
            security_classification=security_level,
            special_provisions=special_provisions,
            status=ContractStatus.ACTIVE
        )

        AuditLog.log_event(
            user=request.user,
            action=AuditAction.CREATE,
            entity_type='Contract',
            entity_id=contract.id,
            entity_repr=f"Contract {contract.contract_number} awarded to {vendor.cage_code}",
            changes={'contract_number': contract_number, 'value': str(total_value)},
            request=request
        )

        messages.success(request, f"Defense Contract {contract.contract_number} successfully registered and activated.")
        return redirect('contract_detail', pk=contract.pk)

    context = {
        'vendors': vendors,
        'officers': officers,
        'ContractType': ContractType,
    }
    return render(request, 'contracts/contract_create.html', context)


@login_required
@role_required(UserRole.CONTRACT_MANAGER)
def contract_add_amendment_view(request, pk):
    contract = get_object_or_404(Contract, pk=pk)

    if request.method == 'POST':
        amendment_num = request.POST.get('amendment_number', '').strip().upper()
        amendment_type = request.POST.get('amendment_type', 'SUPPLEMENTAL')
        effective_date = request.POST.get('effective_date')
        value_change = Decimal(request.POST.get('value_change', '0') or '0')
        scope = request.POST.get('scope_description', '')
        justification = request.POST.get('justification', '')

        mod = ContractAmendment.objects.create(
            contract=contract,
            amendment_number=amendment_num,
            amendment_type=amendment_type,
            effective_date=effective_date,
            value_change=value_change,
            scope_description=scope,
            justification=justification,
            approved_by=request.user,
            is_executed=True
        )

        # Update contract obligated amount and total value if positive/negative
        contract.total_contract_value += value_change
        contract.obligated_amount += value_change
        contract.save(update_fields=['total_contract_value', 'obligated_amount'])

        AuditLog.log_event(
            user=request.user,
            action=AuditAction.UPDATE,
            entity_type='ContractAmendment',
            entity_id=mod.id,
            entity_repr=f"Contract Modification {mod.amendment_number} executed for {contract.contract_number} (${value_change:+,.2f})",
            changes={'value_change': str(value_change)},
            request=request
        )

        messages.success(request, f"Modification {mod.amendment_number} recorded. Contract value updated by ${value_change:+,.2f}.")
        return redirect('contract_detail', pk=contract.pk)

    return redirect('contract_detail', pk=contract.pk)
