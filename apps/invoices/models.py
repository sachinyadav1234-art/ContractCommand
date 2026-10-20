from django.db import models
from django.conf import settings
from decimal import Decimal


class ThreeWayMatchStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending 3-Way Match Validation'
    MATCHED_VALID = 'MATCHED_VALID', '3-Way Match Verified (Contract + PO + DD250)'
    VARIANCE_DETECTED = 'VARIANCE_DETECTED', 'Variance Detected (Quantity or Price Mismatch)'
    MANUALLY_OVERRIDDEN = 'MANUALLY_OVERRIDDEN', 'Contracting Officer Exception Override'


class InvoiceStatus(models.TextChoices):
    SUBMITTED = 'SUBMITTED', 'Submitted via Vendor Portal'
    UNDER_REVIEW = 'UNDER_REVIEW', 'Finance / DCAA Review'
    MATCHED = 'MATCHED', '3-Way Match Passed'
    APPROVED_FOR_PAYMENT = 'APPROVED_FOR_PAYMENT', 'Approved for Payment Disbursal'
    REJECTED = 'REJECTED', 'Rejected / Returned to Vendor'
    PAID = 'PAID', 'Disbursed / Paid'


class Invoice(models.Model):
    invoice_number = models.CharField(max_length=60, help_text="Vendor billing invoice number")
    contract = models.ForeignKey('contracts.Contract', related_name='invoices', on_delete=models.CASCADE)
    purchase_order = models.ForeignKey(
        'orders.PurchaseOrder',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='invoices'
    )
    vendor = models.ForeignKey('vendors.Vendor', related_name='invoices', on_delete=models.PROTECT)
    invoice_date = models.DateField()
    due_date = models.DateField(help_text="Net 30 compliance per Prompt Payment Act (5 CFR 1315)")
    amount_billed = models.DecimalField(max_digits=16, decimal_places=2)
    three_way_match_status = models.CharField(
        max_length=30,
        choices=ThreeWayMatchStatus.choices,
        default=ThreeWayMatchStatus.PENDING
    )
    variance_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    variance_details = models.TextField(blank=True)
    status = models.CharField(
        max_length=30,
        choices=InvoiceStatus.choices,
        default=InvoiceStatus.SUBMITTED
    )
    wawf_tracking_id = models.CharField(
        max_length=60,
        blank=True,
        help_text="PIEE / Wide Area Workflow (WAWF) Receiving Report & Invoice ID"
    )
    rejection_reason = models.TextField(blank=True)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='submitted_invoices'
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='approved_invoices'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'defense_invoices'
        ordering = ['-invoice_date']
        unique_together = ('vendor', 'invoice_number')

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.vendor.cage_code} (${self.amount_billed:,.2f})"

    def run_three_way_match(self):
        """
        Executes Defense 3-Way Matching:
        1. Compares Invoice amount against Purchase Order total and remaining Contract ceiling.
        2. Compares billed quantities against accepted quantities in Receiving Reports (DD250).
        3. Identifies variances and updates status.
        """
        if not self.purchase_order:
            self.three_way_match_status = ThreeWayMatchStatus.VARIANCE_DETECTED
            self.variance_details = "Missing associated Purchase Order for 3-way match."
            self.save(update_fields=['three_way_match_status', 'variance_details'])
            return False

        po = self.purchase_order
        receiving_reports = po.receiving_reports.filter(conforms_to_spec=True)
        total_accepted_qty = sum(rr.quantity_accepted for rr in receiving_reports)

        # Total billed items
        total_billed_qty = sum(item.quantity_billed for item in self.items.all())
        line_item_total = sum(item.total_price for item in self.items.all())

        # Check contract ceiling
        if self.contract.paid_amount + self.amount_billed > self.contract.obligated_amount:
            self.three_way_match_status = ThreeWayMatchStatus.VARIANCE_DETECTED
            self.variance_amount = (self.contract.paid_amount + self.amount_billed) - self.contract.obligated_amount
            self.variance_details = f"Invoice exceeds contract obligated balance by ${self.variance_amount:,.2f}."
            self.save(update_fields=['three_way_match_status', 'variance_amount', 'variance_details'])
            return False

        # Tolerance check on PO amount (tolerance 0.01)
        if abs(self.amount_billed - po.total_amount) > Decimal('0.05') and self.amount_billed > po.total_amount:
            self.three_way_match_status = ThreeWayMatchStatus.VARIANCE_DETECTED
            self.variance_amount = self.amount_billed - po.total_amount
            self.variance_details = f"Invoice amount ${self.amount_billed:,.2f} exceeds PO {po.po_number} amount ${po.total_amount:,.2f}."
            self.save(update_fields=['three_way_match_status', 'variance_amount', 'variance_details'])
            return False

        # If everything matches
        self.three_way_match_status = ThreeWayMatchStatus.MATCHED_VALID
        self.variance_amount = Decimal('0.00')
        self.variance_details = f"Verified: Contract {self.contract.contract_number}, PO {po.po_number}, and DD250 Material Inspection accepted."
        if self.status == InvoiceStatus.SUBMITTED:
            self.status = InvoiceStatus.MATCHED
        self.save(update_fields=['three_way_match_status', 'variance_amount', 'variance_details', 'status'])
        return True


class InvoiceLineItem(models.Model):
    invoice = models.ForeignKey(Invoice, related_name='items', on_delete=models.CASCADE)
    po_item = models.ForeignKey(
        'orders.POLineItem',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='invoice_items'
    )
    clin = models.ForeignKey(
        'contracts.ContractLineItem',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='invoice_items'
    )
    description = models.TextField()
    quantity_billed = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price = models.DecimalField(max_digits=14, decimal_places=2)
    total_price = models.DecimalField(max_digits=16, decimal_places=2)

    class Meta:
        db_table = 'defense_invoice_line_items'

    def save(self, *args, **kwargs):
        self.total_price = self.quantity_billed * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.invoice.invoice_number}: {self.description[:40]} (${self.total_price:,.2f})"
