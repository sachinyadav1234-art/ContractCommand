from django.db import models
from django.conf import settings
from decimal import Decimal


class PaymentMethod(models.TextChoices):
    EFT_ACH = 'EFT_ACH', 'Electronic Funds Transfer (DoD ACH / FedNow)'
    FEDWIRE = 'FEDWIRE', 'Federal Reserve Fedwire Transfer'
    TREASURY_CHECK = 'TREASURY_CHECK', 'U.S. Department of the Treasury Warrant Check'


class PaymentStatus(models.TextChoices):
    SCHEDULED = 'SCHEDULED', 'Scheduled in DFAS Pay System'
    PROCESSING = 'PROCESSING', 'Processing with Treasury'
    DISBURSED = 'DISBURSED', 'Disbursed / Paid in Full'
    FAILED = 'FAILED', 'ACH Return / Payment Failed'
    CANCELLED = 'CANCELLED', 'Cancelled'


class PaymentVoucher(models.Model):
    voucher_number = models.CharField(
        max_length=50,
        unique=True,
        help_text="Standard DoD Standard Disbursing Voucher # e.g. PV-2026-0319"
    )
    invoice = models.ForeignKey('invoices.Invoice', related_name='payments', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=16, decimal_places=2)
    payment_date = models.DateField()
    payment_method = models.CharField(
        max_length=30,
        choices=PaymentMethod.choices,
        default=PaymentMethod.EFT_ACH
    )
    trace_number = models.CharField(
        max_length=100,
        blank=True,
        help_text="Federal Reserve Fedwire IMAD/OMAD or ACH Trace ID"
    )
    disbursing_station_symbol = models.CharField(
        max_length=30,
        default="DSSN-5588",
        help_text="Disbursing Station Symbol Number (DSSN) per DoD FMR"
    )
    status = models.CharField(
        max_length=30,
        choices=PaymentStatus.choices,
        default=PaymentStatus.SCHEDULED
    )
    authorized_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='authorized_vouchers'
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'defense_payment_vouchers'
        ordering = ['-payment_date']

    def __str__(self):
        return f"{self.voucher_number} - ${self.amount:,.2f} ({self.get_status_display()})"

    def record_disbursement(self, authorized_user=None):
        """Disburses payment, updates invoice and contract paid balances."""
        self.status = PaymentStatus.DISBURSED
        if authorized_user:
            self.authorized_by = authorized_user
        self.save(update_fields=['status', 'authorized_by'])

        # Update invoice
        inv = self.invoice
        inv.status = 'PAID'
        inv.save(update_fields=['status'])

        # Update contract
        contract = inv.contract
        contract.paid_amount += self.amount
        contract.save(update_fields=['paid_amount'])


class BudgetLedger(models.Model):
    fiscal_year = models.PositiveIntegerField(default=2026)
    account_code = models.CharField(max_length=100, unique=True, help_text="e.g. AF-3600-RDTE-CYBER")
    title = models.CharField(max_length=255)
    agency_component = models.CharField(max_length=100, default="Department of Defense")
    total_appropriation = models.DecimalField(max_digits=16, decimal_places=2)
    committed_amount = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0.00'))
    obligated_amount = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0.00'))
    disbursed_amount = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0.00'))

    class Meta:
        db_table = 'defense_budget_ledger'
        ordering = ['-fiscal_year', 'account_code']

    def __str__(self):
        return f"[{self.account_code}] {self.title} (FY{self.fiscal_year})"

    @property
    def unobligated_balance(self):
        return self.total_appropriation - self.obligated_amount

    @property
    def undisbursed_balance(self):
        return self.obligated_amount - self.disbursed_amount

    @property
    def execution_rate_percent(self):
        if self.total_appropriation > 0:
            return round((self.disbursed_amount / self.total_appropriation) * 100, 1)
        return 0
