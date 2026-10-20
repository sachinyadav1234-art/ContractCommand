from django.contrib import admin
from .models import Invoice, InvoiceLineItem


class InvoiceLineItemInline(admin.TabularInline):
    model = InvoiceLineItem
    extra = 1
    readonly_fields = ('total_price',)


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'contract', 'vendor', 'invoice_date', 'due_date', 'amount_billed', 'three_way_match_status', 'status')
    list_filter = ('three_way_match_status', 'status', 'invoice_date')
    search_fields = ('invoice_number', 'contract__contract_number', 'vendor__legal_name', 'wawf_tracking_id')
    inlines = [InvoiceLineItemInline]
    readonly_fields = ('created_at', 'updated_at')
