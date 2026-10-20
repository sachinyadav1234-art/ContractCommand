from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import Invoice, InvoiceLineItem, InvoiceStatus, ThreeWayMatchStatus
from apps.contracts.models import Contract, ContractStatus
from apps.orders.models import PurchaseOrder
from apps.accounts.models import UserRole
from apps.accounts.permissions import role_required
from apps.audit.models import AuditLog, AuditAction


@login_required
def invoices_list_view(request):
    user = request.user
    invoices = Invoice.objects.select_related('contract', 'vendor', 'purchase_order').all()

    if user.role == UserRole.VENDOR and user.vendor:
        invoices = invoices.filter(vendor=user.vendor)

    search_query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    match_filter = request.GET.get('match_status', '')

    if search_query:
        invoices = invoices.filter(
            Q(invoice_number__icontains=search_query) |
            Q(contract__contract_number__icontains=search_query) |
            Q(vendor__legal_name__icontains=search_query) |
            Q(wawf_tracking_id__icontains=search_query)
        )
    if status_filter:
        invoices = invoices.filter(status=status_filter)
    if match_filter:
        invoices = invoices.filter(three_way_match_status=match_filter)

    context = {
        'invoices': invoices,
        'search_query': search_query,
        'status_filter': status_filter,
        'match_filter': match_filter,
        'InvoiceStatus': InvoiceStatus,
        'ThreeWayMatchStatus': ThreeWayMatchStatus,
    }
    return render(request, 'invoices/invoices_list.html', context)


@login_required
def invoice_detail_view(request, pk):
    user = request.user
    invoice = get_object_or_404(Invoice.objects.select_related('contract', 'vendor', 'purchase_order', 'approved_by'), pk=pk)

    if user.role == UserRole.VENDOR and invoice.vendor != user.vendor:
        messages.error(request, "Unauthorized access to invoice.")
        return redirect('invoices_list')

    items = invoice.items.all()
    po = invoice.purchase_order
    receiving_reports = po.receiving_reports.all() if po else []

    # Handle 3-way match action
    if request.method == 'POST' and 'run_match' in request.POST:
        match_passed = invoice.run_three_way_match()
        AuditLog.log_event(
            user=user,
            action=AuditAction.UPDATE,
            entity_type='Invoice',
            entity_id=invoice.id,
            entity_repr=f"3-Way Match Verification Run for {invoice.invoice_number}: {invoice.get_three_way_match_status_display()}",
            request=request
        )
        if match_passed:
            messages.success(request, f"3-Way Match PASSED: Contract, Purchase Order {po.po_number if po else ''}, and DD250 receiving quantities fully validated.")
        else:
            messages.warning(request, f"3-Way Match FAILED: {invoice.variance_details}")
        return redirect('invoice_detail', pk=pk)

    # Handle approval for payment
    if request.method == 'POST' and 'approve_payment' in request.POST:
        if not (user.is_superuser or user.role in (UserRole.ADMIN, UserRole.FINANCE_OFFICER, UserRole.CONTRACT_MANAGER)):
            messages.error(request, "Only Finance Officers or Contracting Officers can approve invoices for payment.")
            return redirect('invoice_detail', pk=pk)

        invoice.status = InvoiceStatus.APPROVED_FOR_PAYMENT
        invoice.approved_by = user
        invoice.save(update_fields=['status', 'approved_by'])

        # Update contract invoiced amount
        invoice.contract.invoiced_amount += invoice.amount_billed
        invoice.contract.save(update_fields=['invoiced_amount'])

        AuditLog.log_event(
            user=user,
            action=AuditAction.APPROVE,
            entity_type='Invoice',
            entity_id=invoice.id,
            entity_repr=f"Invoice {invoice.invoice_number} Approved for DFAS Payment (${invoice.amount_billed:,.2f})",
            request=request
        )
        messages.success(request, f"Invoice {invoice.invoice_number} approved for disbursement.")
        return redirect('invoice_detail', pk=pk)

    context = {
        'invoice': invoice,
        'items': items,
        'receiving_reports': receiving_reports,
        'ThreeWayMatchStatus': ThreeWayMatchStatus,
        'InvoiceStatus': InvoiceStatus,
    }
    return render(request, 'invoices/invoice_detail.html', context)


@login_required
def invoice_create_view(request):
    user = request.user
    if user.role == UserRole.VENDOR and user.vendor:
        contracts = Contract.objects.filter(vendor=user.vendor, status=ContractStatus.ACTIVE)
        purchase_orders = PurchaseOrder.objects.filter(vendor=user.vendor)
    else:
        contracts = Contract.objects.filter(status=ContractStatus.ACTIVE)
        purchase_orders = PurchaseOrder.objects.all()

    if request.method == 'POST':
        invoice_num = request.POST.get('invoice_number', '').strip().upper()
        contract_id = request.POST.get('contract')
        po_id = request.POST.get('purchase_order')
        inv_date = request.POST.get('invoice_date')
        due_date = request.POST.get('due_date')
        if not inv_date:
            from datetime import date
            inv_date = date.today().isoformat()
        if not due_date:
            from datetime import date, timedelta
            due_date = (date.today() + timedelta(days=30)).isoformat()
        amount_billed = Decimal(request.POST.get('amount_billed', '0') or '0')
        wawf = request.POST.get('wawf_tracking_id', '').strip()

        contract = get_object_or_404(Contract, pk=contract_id)
        po = PurchaseOrder.objects.filter(pk=po_id).first() if po_id else None
        vendor = user.vendor if (user.role == UserRole.VENDOR and user.vendor) else contract.vendor

        inv = Invoice.objects.create(
            invoice_number=invoice_num,
            contract=contract,
            purchase_order=po,
            vendor=vendor,
            invoice_date=inv_date,
            due_date=due_date,
            amount_billed=amount_billed,
            wawf_tracking_id=wawf,
            submitted_by=user,
            status=InvoiceStatus.SUBMITTED
        )

        # Create line items
        descriptions = request.POST.getlist('item_description')
        quantities = request.POST.getlist('item_quantity')
        prices = request.POST.getlist('item_price')

        for i in range(len(descriptions)):
            if descriptions[i].strip():
                qty = Decimal(quantities[i] or '1')
                price = Decimal(prices[i] or '0')
                InvoiceLineItem.objects.create(
                    invoice=inv,
                    description=descriptions[i].strip(),
                    quantity_billed=qty,
                    unit_price=price,
                    total_price=qty * price
                )

        # Trigger initial automated match check
        inv.run_three_way_match()

        AuditLog.log_event(
            user=user,
            action=AuditAction.CREATE,
            entity_type='Invoice',
            entity_id=inv.id,
            entity_repr=f"Invoice {inv.invoice_number} submitted by {vendor.cage_code} (${inv.amount_billed:,.2f})",
            request=request
        )

        messages.success(request, f"Invoice {inv.invoice_number} submitted to Defense Finance. Initial 3-way match status: {inv.get_three_way_match_status_display()}.")
        return redirect('invoice_detail', pk=inv.pk)

    context = {
        'contracts': contracts,
        'purchase_orders': purchase_orders,
    }
    return render(request, 'invoices/invoice_create.html', context)
