import json
import csv
from decimal import Decimal
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.db.models import Sum, Count, Avg
from django.utils import timezone

from apps.accounts.models import UserRole
from apps.contracts.models import Contract, ContractStatus, ContractType
from apps.vendors.models import Vendor, VendorStatus, BusinessType
from apps.procurement.models import PurchaseRequisition, RequisitionStatus, Solicitation
from apps.orders.models import PurchaseOrder, POStatus
from apps.invoices.models import Invoice, InvoiceStatus, ThreeWayMatchStatus
from apps.payments.models import PaymentVoucher, BudgetLedger, PaymentStatus
from apps.approvals.models import ApprovalRequest, ApprovalStatus
from apps.audit.models import AuditLog


@login_required
def dashboard_view(request):
    user = request.user

    # Role scoping for Vendor accounts
    if user.role == UserRole.VENDOR and user.vendor:
        contracts_qs = Contract.objects.filter(vendor=user.vendor)
        orders_qs = PurchaseOrder.objects.filter(vendor=user.vendor)
        invoices_qs = Invoice.objects.filter(vendor=user.vendor)
    else:
        contracts_qs = Contract.objects.all()
        orders_qs = PurchaseOrder.objects.all()
        invoices_qs = Invoice.objects.all()

    # KPI Aggregates
    total_contract_val = contracts_qs.aggregate(v=Sum('total_contract_value'))['v'] or Decimal('0.00')
    total_obligated = contracts_qs.aggregate(v=Sum('obligated_amount'))['v'] or Decimal('0.00')
    total_paid = contracts_qs.aggregate(v=Sum('paid_amount'))['v'] or Decimal('0.00')
    active_contracts_count = contracts_qs.filter(status=ContractStatus.ACTIVE).count()

    pending_approvals = ApprovalRequest.objects.filter(status=ApprovalStatus.PENDING)
    if user.role == UserRole.PROCUREMENT_MANAGER:
        pending_approvals = pending_approvals.filter(steps__required_role='PROCUREMENT_MANAGER', steps__decision='PENDING')
    elif user.role == UserRole.CONTRACT_MANAGER:
        pending_approvals = pending_approvals.filter(steps__required_role='CONTRACT_MANAGER', steps__decision='PENDING')
    elif user.role == UserRole.FINANCE_OFFICER:
        pending_approvals = pending_approvals.filter(steps__required_role='FINANCE_OFFICER', steps__decision='PENDING')

    pending_invoices_count = invoices_qs.filter(status=InvoiceStatus.SUBMITTED).count()
    variance_count = invoices_qs.filter(three_way_match_status=ThreeWayMatchStatus.VARIANCE_DETECTED).count()
    active_vendors_count = Vendor.objects.filter(status=VendorStatus.ACTIVE_CLEARED).count()
    priority_requisitions = PurchaseRequisition.objects.filter(
        priority__in=['PRIORITY', 'URGENT'],
        status__in=[RequisitionStatus.DRAFT, RequisitionStatus.PENDING_APPROVAL]
    )[:5]

    # Chart 1: Spend by Contract Type
    contract_type_data = []
    type_labels = []
    for ctype in ContractType:
        val = contracts_qs.filter(contract_type=ctype.value).aggregate(s=Sum('total_contract_value'))['s'] or Decimal('0.00')
        if val > 0:
            type_labels.append(ctype.label.split('(')[0].strip())
            contract_type_data.append(float(val))

    # Chart 2: Small Business & Set-Aside Breakdown
    set_aside_labels = []
    set_aside_data = []
    for btype in BusinessType:
        count = Vendor.objects.filter(business_type=btype.value).count()
        if count > 0:
            set_aside_labels.append(btype.label)
            set_aside_data.append(count)

    # Chart 3: Financial Summary Comparison
    financial_data = {
        'labels': ['Total Value', 'Obligated', 'Paid / Disbursed'],
        'values': [float(total_contract_val), float(total_obligated), float(total_paid)]
    }

    recent_contracts = contracts_qs.select_related('vendor', 'contracting_officer')[:6]
    recent_invoices = invoices_qs.select_related('contract', 'vendor')[:6]
    recent_audits = AuditLog.objects.all()[:8]

    context = {
        'total_contract_val': total_contract_val,
        'total_obligated': total_obligated,
        'total_paid': total_paid,
        'active_contracts_count': active_contracts_count,
        'pending_approvals_count': pending_approvals.count(),
        'pending_approvals_list': pending_approvals[:5],
        'pending_invoices_count': pending_invoices_count,
        'variance_count': variance_count,
        'active_vendors_count': active_vendors_count,
        'priority_requisitions': priority_requisitions,
        'recent_contracts': recent_contracts,
        'recent_invoices': recent_invoices,
        'recent_audits': recent_audits,
        'chart_contract_type_labels': json.dumps(type_labels),
        'chart_contract_type_values': json.dumps(contract_type_data),
        'chart_set_aside_labels': json.dumps(set_aside_labels),
        'chart_set_aside_values': json.dumps(set_aside_data),
        'chart_financial_labels': json.dumps(financial_data['labels']),
        'chart_financial_values': json.dumps(financial_data['values']),
    }
    return render(request, 'reports/dashboard.html', context)


@login_required
def reports_hub_view(request):
    """Full Analytics & Reporting suite with breakdown tables and export options."""
    contracts = Contract.objects.select_related('vendor')
    vendors = Vendor.objects.prefetch_related('evaluations')
    invoices = Invoice.objects.select_related('contract', 'vendor')
    ledger = BudgetLedger.objects.all()

    # Vendor CPARS Score rankings
    vendor_cpars = []
    for v in vendors:
        avg_score = v.average_cpars_rating
        vendor_cpars.append({
            'vendor': v,
            'avg_score': avg_score or 0.0,
            'contract_count': v.contracts.count(),
            'total_awarded': v.contracts.aggregate(s=Sum('total_contract_value'))['s'] or Decimal('0.00'),
            'total_paid': v.contracts.aggregate(s=Sum('paid_amount'))['s'] or Decimal('0.00')
        })
    vendor_cpars = sorted(vendor_cpars, key=lambda x: x['total_awarded'], reverse=True)

    context = {
        'contracts': contracts,
        'vendor_cpars': vendor_cpars,
        'invoices': invoices,
        'ledger': ledger,
        'total_appropriation': ledger.aggregate(s=Sum('total_appropriation'))['s'] or Decimal('0.00'),
        'total_obligated': ledger.aggregate(s=Sum('obligated_amount'))['s'] or Decimal('0.00'),
        'total_disbursed': ledger.aggregate(s=Sum('disbursed_amount'))['s'] or Decimal('0.00'),
    }
    return render(request, 'reports/reports_hub.html', context)


@login_required
def export_contracts_csv(request):
    """Export Defense Contracts ledger to CSV for DCAA auditing."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="Defense_Contracts_Report_{timezone.now():%Y%m%d}.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Contract Number', 'Title', 'Contract Type', 'CAGE Code', 'Vendor Legal Name',
        'Total Contract Value', 'Obligated Amount', 'Paid Amount', 'Remaining Balance',
        'Effective Date', 'Target Completion Date', 'Status', 'Security Classification'
    ])

    for c in Contract.objects.select_related('vendor').all():
        writer.writerow([
            c.contract_number,
            c.title,
            c.get_contract_type_display(),
            c.vendor.cage_code,
            c.vendor.legal_name,
            f"{c.total_contract_value:.2f}",
            f"{c.obligated_amount:.2f}",
            f"{c.paid_amount:.2f}",
            f"{c.remaining_ceiling:.2f}",
            c.effective_date,
            c.target_completion_date,
            c.get_status_display(),
            c.get_security_classification_display()
        ])

    return response


@login_required
def export_invoices_csv(request):
    """Export Invoice & 3-Way Match ledger to CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="Invoices_3WayMatch_Report_{timezone.now():%Y%m%d}.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Invoice Number', 'Contract Number', 'Purchase Order', 'Vendor Legal Name', 'CAGE Code',
        'Amount Billed', '3-Way Match Status', 'Variance Amount', 'Status', 'Invoice Date', 'Due Date'
    ])

    for inv in Invoice.objects.select_related('contract', 'vendor', 'purchase_order').all():
        writer.writerow([
            inv.invoice_number,
            inv.contract.contract_number,
            inv.purchase_order.po_number if inv.purchase_order else 'N/A',
            inv.vendor.legal_name,
            inv.vendor.cage_code,
            f"{inv.amount_billed:.2f}",
            inv.get_three_way_match_status_display(),
            f"{inv.variance_amount:.2f}",
            inv.get_status_display(),
            inv.invoice_date,
            inv.due_date
        ])

    return response
