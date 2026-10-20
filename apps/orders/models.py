from django.db import models
from django.conf import settings
from decimal import Decimal


class POStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    ISSUED = 'ISSUED', 'Issued to Vendor'
    ACKNOWLEDGED = 'ACKNOWLEDGED', 'Acknowledged by Vendor'
    PARTIALLY_FULFILLED = 'PARTIALLY_FULFILLED', 'Partially Received'
    FULFILLED = 'FULFILLED', 'Fully Received & Inspected'
    CANCELLED = 'CANCELLED', 'Cancelled'


class FOBPoint(models.TextChoices):
    ORIGIN = 'ORIGIN', 'F.O.B. Origin (Vendor Facility)'
    DESTINATION = 'DESTINATION', 'F.O.B. Destination (Government Depot)'


class PurchaseOrder(models.Model):
    po_number = models.CharField(max_length=50, unique=True, help_text="e.g. PO-2026-0108")
    contract = models.ForeignKey('contracts.Contract', related_name='purchase_orders', on_delete=models.CASCADE)
    vendor = models.ForeignKey('vendors.Vendor', related_name='purchase_orders', on_delete=models.PROTECT)
    issue_date = models.DateField()
    delivery_deadline = models.DateField()
    fob_point = models.CharField(max_length=20, choices=FOBPoint.choices, default=FOBPoint.DESTINATION)
    shipping_address = models.TextField(
        default="Defense Logistics Agency Depot, Bldg 400, New Cumberland, PA 17070"
    )
    billing_address = models.TextField(
        default="Defense Finance and Accounting Service (DFAS), Columbus Center, Columbus, OH 43213"
    )
    total_amount = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0.00'))
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='issued_orders'
    )
    status = models.CharField(max_length=30, choices=POStatus.choices, default=POStatus.DRAFT)
    special_instructions = models.TextField(blank=True, help_text="ITAR markings, packaging spec MIL-STD-2073, etc.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'defense_purchase_orders'
        ordering = ['-issue_date']

    def __str__(self):
        return f"{self.po_number} - {self.vendor.cage_code} (${self.total_amount:,.2f})"

    def recalculate_total(self):
        self.total_amount = sum(item.total_price for item in self.items.all())
        self.save(update_fields=['total_amount'])


class POLineItem(models.Model):
    po = models.ForeignKey(PurchaseOrder, related_name='items', on_delete=models.CASCADE)
    item_number = models.PositiveIntegerField(default=1)
    clin = models.ForeignKey(
        'contracts.ContractLineItem',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='po_items'
    )
    description = models.TextField()
    quantity_ordered = models.DecimalField(max_digits=12, decimal_places=2)
    quantity_received = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    unit_price = models.DecimalField(max_digits=14, decimal_places=2)
    total_price = models.DecimalField(max_digits=16, decimal_places=2)

    class Meta:
        db_table = 'defense_po_line_items'
        ordering = ['item_number']

    def save(self, *args, **kwargs):
        self.total_price = self.quantity_ordered * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.po.po_number} Item #{self.item_number}: {self.description[:40]}"


class ReceivingReport(models.Model):
    report_number = models.CharField(max_length=50, unique=True, help_text="e.g. DD250-2026-0089")
    purchase_order = models.ForeignKey(PurchaseOrder, related_name='receiving_reports', on_delete=models.CASCADE)
    inspection_location = models.CharField(max_length=200, default="Naval Air Station Patuxent River, MD")
    received_date = models.DateField()
    quantity_accepted = models.DecimalField(max_digits=12, decimal_places=2)
    quantity_rejected = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    rejection_reason = models.TextField(blank=True)
    conforms_to_spec = models.BooleanField(
        default=True,
        help_text="Items meet Military Specifications / Statement of Work conformance"
    )
    inspector_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='receiving_inspections',
        help_text="DCMA QA Specialist or Military Receiving Officer"
    )
    dd_form_250_certified = models.BooleanField(default=True, help_text="Official DD Form 250 certification verified")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'defense_receiving_reports'
        ordering = ['-received_date']

    def __str__(self):
        return f"DD250: {self.report_number} for {self.purchase_order.po_number}"
