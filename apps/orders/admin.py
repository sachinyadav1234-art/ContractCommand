from django.contrib import admin
from .models import PurchaseOrder, POLineItem, ReceivingReport


class POLineItemInline(admin.TabularInline):
    model = POLineItem
    extra = 1
    readonly_fields = ('total_price',)


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ('po_number', 'contract', 'vendor', 'issue_date', 'delivery_deadline', 'total_amount', 'status')
    list_filter = ('status', 'fob_point', 'issue_date')
    search_fields = ('po_number', 'contract__contract_number', 'vendor__legal_name')
    inlines = [POLineItemInline]


@admin.register(ReceivingReport)
class ReceivingReportAdmin(admin.ModelAdmin):
    list_display = ('report_number', 'purchase_order', 'received_date', 'quantity_accepted', 'quantity_rejected', 'conforms_to_spec', 'inspector_officer')
    list_filter = ('conforms_to_spec', 'received_date')
    search_fields = ('report_number', 'purchase_order__po_number', 'inspection_location')
