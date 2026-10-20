from decimal import Decimal
import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .models import PaymentVoucher, BudgetLedger, PaymentStatus, PaymentMethod
from apps.invoices.models import Invoice, InvoiceStatus
from apps.accounts.models import UserRole
from apps.accounts.permissions import role_required
from apps.audit.models import AuditLog, AuditAction


@login_required
def payments_list_view(request):
    user = request.user
    vouchers = PaymentVoucher.objects.select_related('invoice__contract', 'invoice__vendor', 'authorized_by').all()

    if user.role == UserRole.VENDOR and user.vendor:
        vouchers = vouchers.filter(invoice__vendor=user.vendor)

    status_filter = request.GET.get('status', '')
    if status_filter:
        vouchers = vouchers.filter(status=status_filter)

    # Approved invoices ready for voucher generation (Finance role only)
    approved_invoices = []
    if user.role in (UserRole.ADMIN, UserRole.FINANCE_OFFICER):
        approved_invoices = Invoice.objects.filter(status=InvoiceStatus.APPROVED_FOR_PAYMENT).exclude(payments__status=PaymentStatus.DISBURSED)

    context = {
        'vouchers': vouchers,
        'approved_invoices': approved_invoices,
        'status_filter': status_filter,
        'PaymentStatus': PaymentStatus,
    }
    return render(request, 'payments/payments_list.html', context)


@login_required
@role_required(UserRole.FINANCE_OFFICER)
def payment_voucher_create_view(request, invoice_id):
    invoice = get_object_or_404(Invoice, pk=invoice_id)
    if request.method == 'POST':
        voucher_num = request.POST.get('voucher_number') or f"PV-{timezone.now():%Y%m%d}-{uuid.uuid4().hex[:4].upper()}"
        payment_date = request.POST.get('payment_date')
        if not payment_date:
            payment_date = timezone.now().date()
        method = request.POST.get('payment_method') or 'EFT_ACH'
        notes = request.POST.get('notes', '')

        trace = f"ACH-{timezone.now():%Y%m%d%H%M}-{uuid.uuid4().hex[:8].upper()}"

        voucher = PaymentVoucher.objects.create(
            voucher_number=voucher_num,
            invoice=invoice,
            amount=invoice.amount_billed,
            payment_date=payment_date,
            payment_method=method,
            trace_number=trace,
            disbursing_station_symbol="DSSN-5588",
            status=PaymentStatus.DISBURSED,
            authorized_by=request.user,
            notes=notes
        )

        voucher.record_disbursement(authorized_user=request.user)

        AuditLog.log_event(
            user=request.user,
            action=AuditAction.DISBURSE,
            entity_type='PaymentVoucher',
            entity_id=voucher.id,
            entity_repr=f"DFAS Disbursement of ${voucher.amount:,.2f} executed for Invoice {invoice.invoice_number} (Trace: {trace})",
            request=request
        )

        messages.success(request, f"Payment Voucher {voucher.voucher_number} successfully disbursed. ACH Trace: {trace}.")
        return redirect('payments_list')

    return render(request, 'payments/voucher_create.html', {
        'invoice': invoice,
        'PaymentMethod': PaymentMethod,
    })


@login_required
def budget_ledger_view(request):
    ledger = BudgetLedger.objects.all()
    total_appropriation = sum(b.total_appropriation for b in ledger)
    total_committed = sum(b.committed_amount for b in ledger)
    total_obligated = sum(b.obligated_amount for b in ledger)
    total_disbursed = sum(b.disbursed_amount for b in ledger)

    context = {
        'ledger': ledger,
        'total_appropriation': total_appropriation,
        'total_committed': total_committed,
        'total_obligated': total_obligated,
        'total_disbursed': total_disbursed,
    }
    return render(request, 'payments/budget_ledger.html', context)
