from django.contrib import admin
from .models import PaymentVoucher, BudgetLedger


@admin.register(PaymentVoucher)
class PaymentVoucherAdmin(admin.ModelAdmin):
    list_display = ('voucher_number', 'invoice', 'amount', 'payment_date', 'payment_method', 'status', 'trace_number')
    list_filter = ('status', 'payment_method', 'payment_date')
    search_fields = ('voucher_number', 'invoice__invoice_number', 'trace_number')


@admin.register(BudgetLedger)
class BudgetLedgerAdmin(admin.ModelAdmin):
    list_display = ('account_code', 'title', 'fiscal_year', 'total_appropriation', 'obligated_amount', 'disbursed_amount')
    list_filter = ('fiscal_year', 'agency_component')
    search_fields = ('account_code', 'title')
