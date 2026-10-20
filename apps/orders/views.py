from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import PurchaseOrder, POLineItem, ReceivingReport, POStatus, FOBPoint
from apps.contracts.models import Contract, ContractStatus
from apps.accounts.models import UserRole
from apps.accounts.permissions import role_required
from apps.audit.models import AuditLog, AuditAction


@login_required
def orders_list_view(request):
    user = request.user
    orders = PurchaseOrder.objects.select_related('contract', 'vendor', 'issued_by').all()

    if user.role == UserRole.VENDOR and user.vendor:
        orders = orders.filter(vendor=user.vendor)

    search_query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')

    if search_query:
        orders = orders.filter(
            Q(po_number__icontains=search_query) |
            Q(contract__contract_number__icontains=search_query) |
            Q(vendor__legal_name__icontains=search_query)
        )
    if status_filter:
        orders = orders.filter(status=status_filter)

    context = {
        'orders': orders,
        'search_query': search_query,
        'status_filter': status_filter,
        'POStatus': POStatus,
    }
    return render(request, 'orders/orders_list.html', context)


@login_required
def order_detail_view(request, pk):
    user = request.user
    order = get_object_or_404(PurchaseOrder.objects.select_related('contract', 'vendor', 'issued_by'), pk=pk)

    if user.role == UserRole.VENDOR and order.vendor != user.vendor:
        messages.error(request, "Unauthorized access to purchase order.")
        return redirect('orders_list')

    items = order.items.select_related('clin').all()
    receiving_reports = order.receiving_reports.select_related('inspector_officer').all()

    # Vendor acknowledge action
    if request.method == 'POST' and 'acknowledge_order' in request.POST:
        if order.status == POStatus.ISSUED:
            order.status = POStatus.ACKNOWLEDGED
            order.save(update_fields=['status'])
            AuditLog.log_event(
                user=user,
                action=AuditAction.STATUS_CHANGE,
                entity_type='PurchaseOrder',
                entity_id=order.id,
                entity_repr=f"Purchase Order {order.po_number} acknowledged by vendor",
                request=request
            )
            messages.success(request, f"Purchase Order {order.po_number} acknowledged.")
            return redirect('order_detail', pk=pk)

    context = {
        'order': order,
        'items': items,
        'receiving_reports': receiving_reports,
    }
    return render(request, 'orders/order_detail.html', context)


@login_required
@role_required(UserRole.CONTRACT_MANAGER, UserRole.PROCUREMENT_MANAGER)
def order_create_view(request):
    contracts = Contract.objects.filter(status=ContractStatus.ACTIVE)

    if request.method == 'POST':
        po_number = request.POST.get('po_number', '').strip().upper()
        contract_id = request.POST.get('contract')
        issue_date = request.POST.get('issue_date')
        delivery_date = request.POST.get('delivery_deadline') or request.POST.get('delivery_date')
        if not issue_date:
            from datetime import date
            issue_date = date.today().isoformat()
        if not delivery_date:
            from datetime import date, timedelta
            delivery_date = (date.today() + timedelta(days=60)).isoformat()
        fob = request.POST.get('fob_point', 'DESTINATION')
        shipping = request.POST.get('shipping_address', '').strip()
        billing = request.POST.get('billing_address', '').strip()
        special = request.POST.get('special_instructions', '').strip()

        contract = get_object_or_404(Contract, pk=contract_id)
        order = PurchaseOrder.objects.create(
            po_number=po_number,
            contract=contract,
            vendor=contract.vendor,
            issue_date=issue_date,
            delivery_deadline=delivery_date,
            fob_point=fob,
            shipping_address=shipping or "DLA Depot, Bldg 400, New Cumberland, PA 17070",
            billing_address=billing or "DFAS Columbus, OH 43213",
            special_instructions=special,
            issued_by=request.user,
            status=POStatus.ISSUED
        )

        # Parse items from form
        descriptions = request.POST.getlist('item_description')
        quantities = request.POST.getlist('item_quantity')
        prices = request.POST.getlist('item_price')
        clin_ids = request.POST.getlist('item_clin')

        for i in range(len(descriptions)):
            if descriptions[i].strip():
                qty = Decimal(quantities[i] or '1')
                price = Decimal(prices[i] or '0')
                clin_id = clin_ids[i] if i < len(clin_ids) and clin_ids[i] else None
                POLineItem.objects.create(
                    po=order,
                    item_number=i + 1,
                    clin_id=clin_id,
                    description=descriptions[i].strip(),
                    quantity_ordered=qty,
                    unit_price=price,
                    total_price=qty * price
                )

        order.recalculate_total()

        AuditLog.log_event(
            user=request.user,
            action=AuditAction.CREATE,
            entity_type='PurchaseOrder',
            entity_id=order.id,
            entity_repr=f"PO {order.po_number} issued under {contract.contract_number} (${order.total_amount:,.2f})",
            request=request
        )

        messages.success(request, f"Purchase Order {order.po_number} successfully issued.")
        return redirect('order_detail', pk=order.pk)

    context = {
        'contracts': contracts,
        'FOBPoint': FOBPoint,
    }
    return render(request, 'orders/order_create.html', context)


@login_required
@role_required(UserRole.CONTRACT_MANAGER, UserRole.PROCUREMENT_MANAGER, UserRole.AUDITOR)
def receiving_report_create_view(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)

    if request.method == 'POST':
        report_number = request.POST.get('report_number', '').strip().upper()
        location = request.POST.get('inspection_location', '').strip()
        received_date = request.POST.get('received_date')
        qty_accepted = Decimal(request.POST.get('quantity_accepted', '0') or '0')
        qty_rejected = Decimal(request.POST.get('quantity_rejected', '0') or '0')
        rejection_reason = request.POST.get('rejection_reason', '').strip()
        conforms = request.POST.get('conforms_to_spec') == 'on'
        notes = request.POST.get('notes', '').strip()

        rr = ReceivingReport.objects.create(
            report_number=report_number,
            purchase_order=order,
            inspection_location=location,
            received_date=received_date,
            quantity_accepted=qty_accepted,
            quantity_rejected=qty_rejected,
            rejection_reason=rejection_reason,
            conforms_to_spec=conforms,
            inspector_officer=request.user,
            dd_form_250_certified=True,
            notes=notes
        )

        # Update order status
        if conforms and qty_accepted > 0:
            order.status = POStatus.FULFILLED
            order.save(update_fields=['status'])

        AuditLog.log_event(
            user=request.user,
            action=AuditAction.CREATE,
            entity_type='ReceivingReport',
            entity_id=rr.id,
            entity_repr=f"DD Form 250 Material Inspection {rr.report_number} filed for {order.po_number}",
            request=request
        )

        messages.success(request, f"DD Form 250 Receiving Report {rr.report_number} certified.")
        return redirect('order_detail', pk=order.pk)

    return render(request, 'orders/receiving_report_create.html', {'order': order})
