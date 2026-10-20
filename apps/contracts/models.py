from django.db import models
from django.conf import settings
from decimal import Decimal


class ContractType(models.TextChoices):
    FIRM_FIXED_PRICE = 'FFP', 'Firm-Fixed-Price (FFP / FAR 16.202)'
    COST_PLUS_FIXED_FEE = 'CPFF', 'Cost-Plus-Fixed-Fee (CPFF / FAR 16.306)'
    TIME_AND_MATERIALS = 'TM', 'Time-and-Materials (T&M / FAR 16.601)'
    COST_PLUS_INCENTIVE = 'CPIF', 'Cost-Plus-Incentive-Fee (CPIF / FAR 16.405)'
    IDIQ = 'IDIQ', 'Indefinite-Delivery / Indefinite-Quantity (IDIQ / FAR 16.5)'


class ContractStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Drafting'
    UNDER_REVIEW = 'UNDER_REVIEW', 'Legal & Contracting Review'
    PENDING_AWARD = 'PENDING_AWARD', 'Pending Formal Award Signature'
    ACTIVE = 'ACTIVE', 'Active / In-Execution'
    AMENDMENT_PENDING = 'AMENDMENT_PENDING', 'Amendment Pending'
    ON_HOLD = 'ON_HOLD', 'Suspended / Stop Work Order'
    COMPLETED = 'COMPLETED', 'Completed / Closeout in Progress'
    CLOSED_OUT = 'CLOSED_OUT', 'Closed Out (Final DCMA/DCAA Audit Complete)'
    TERMINATED = 'TERMINATED', 'Terminated (Convenience or Default)'


class CLINType(models.TextChoices):
    SUPPLIES = 'SUPPLIES', 'Hardware & Supplies'
    SERVICES = 'SERVICES', 'Technical Services'
    R_AND_D = 'R_AND_D', 'Research & Development'
    DATA_CDRL = 'DATA_CDRL', 'Contract Data Requirements List (CDRL)'
    TRAVEL_ODC = 'TRAVEL_ODC', 'Travel & Other Direct Costs (ODC)'


class AmendmentType(models.TextChoices):
    ADMINISTRATIVE = 'ADMINISTRATIVE', 'Administrative Modification'
    SUPPLEMENTAL_AGREEMENT = 'SUPPLEMENTAL', 'Bilateral Supplemental Agreement (P-Series)'
    CHANGE_ORDER = 'CHANGE_ORDER', 'Unilateral Change Order'
    FUNDING_ACTION = 'FUNDING_ACTION', 'Incremental Funding De-obligation / Obligation'
    EXERCISE_OPTION = 'EXERCISE_OPTION', 'Exercise of Contract Option Period'
    TERMINATION = 'TERMINATION', 'Partial or Total Termination'


class MilestoneStatus(models.TextChoices):
    SCHEDULED = 'SCHEDULED', 'Scheduled'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    SUBMITTED = 'SUBMITTED', 'Submitted for Acceptance'
    ACCEPTED = 'ACCEPTED', 'Accepted & Approved'
    REVISE_RESUBMIT = 'REVISE', 'Returned for Rework'


class Contract(models.Model):
    contract_number = models.CharField(
        max_length=60,
        unique=True,
        help_text="Standard DoD Procurement Instrument Identifier (PIID) e.g. FA8650-26-C-1042"
    )
    title = models.CharField(max_length=255)
    contract_type = models.CharField(
        max_length=15,
        choices=ContractType.choices,
        default=ContractType.FIRM_FIXED_PRICE
    )
    solicitation = models.ForeignKey(
        'procurement.Solicitation',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='contracts'
    )
    requisition = models.ForeignKey(
        'procurement.PurchaseRequisition',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='contracts'
    )
    vendor = models.ForeignKey('vendors.Vendor', on_delete=models.PROTECT, related_name='contracts')
    contracting_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='managed_contracts',
        help_text="Warranted Contracting Officer (KO)"
    )
    program_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='supervised_contracts',
        help_text="Government Program Manager (PM) / COR"
    )
    security_classification = models.CharField(
        max_length=30,
        choices=[
            ('UNCLASSIFIED', 'Unclassified // CUI'),
            ('CONFIDENTIAL', 'Confidential'),
            ('SECRET', 'Secret'),
            ('TOP_SECRET', 'Top Secret'),
            ('TOP_SECRET_SCI', 'Top Secret / SCI'),
        ],
        default='UNCLASSIFIED'
    )
    total_contract_value = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        help_text="Total ceiling or negotiated value"
    )
    obligated_amount = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Total funds legally obligated to date"
    )
    invoiced_amount = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Cumulative total submitted on invoices"
    )
    paid_amount = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Cumulative total disbursed to vendor"
    )
    effective_date = models.DateField()
    target_completion_date = models.DateField()
    actual_completion_date = models.DateField(null=True, blank=True)
    special_provisions = models.TextField(
        blank=True,
        help_text="DFARS 252.204-7012 (Safeguarding CDI), ITAR, FAR 52.204-21, CMMC compliance clauses"
    )
    status = models.CharField(
        max_length=30,
        choices=ContractStatus.choices,
        default=ContractStatus.DRAFT
    )
    closeout_date = models.DateField(null=True, blank=True)
    closeout_notes = models.TextField(blank=True, help_text="Final inventory, patent clearance, and de-obligation notes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'defense_contracts'
        ordering = ['-effective_date']

    def __str__(self):
        return f"{self.contract_number} - {self.title} ({self.vendor.cage_code})"

    @property
    def remaining_ceiling(self):
        return self.total_contract_value - self.obligated_amount

    @property
    def remaining_unpaid_obligation(self):
        return self.obligated_amount - self.paid_amount

    @property
    def burn_rate_percent(self):
        if self.total_contract_value > 0:
            return round((self.paid_amount / self.total_contract_value) * 100, 1)
        return 0


class ContractLineItem(models.Model):
    contract = models.ForeignKey(Contract, related_name='clins', on_delete=models.CASCADE)
    clin_number = models.CharField(max_length=20, help_text="4-digit standard DoD CLIN (e.g. 0001, 0002)")
    title = models.CharField(max_length=255)
    description = models.TextField()
    clin_type = models.CharField(max_length=30, choices=CLINType.choices, default=CLINType.SUPPLIES)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_of_measure = models.CharField(max_length=20, default='EA')
    unit_price = models.DecimalField(max_digits=14, decimal_places=2)
    total_price = models.DecimalField(max_digits=16, decimal_places=2)
    funding_code = models.CharField(
        max_length=100,
        blank=True,
        help_text="Accounting Classification Reference Number (ACRN) / LOA"
    )
    is_funded = models.BooleanField(default=True)

    class Meta:
        db_table = 'defense_contract_clins'
        ordering = ['clin_number']
        unique_together = ('contract', 'clin_number')

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"CLIN {self.clin_number}: {self.title} (${self.total_price:,.2f})"


class ContractAmendment(models.Model):
    contract = models.ForeignKey(Contract, related_name='amendments', on_delete=models.CASCADE)
    amendment_number = models.CharField(max_length=30, help_text="e.g. P00001, P00002 or A00001")
    amendment_type = models.CharField(
        max_length=30,
        choices=AmendmentType.choices,
        default=AmendmentType.SUPPLEMENTAL_AGREEMENT
    )
    effective_date = models.DateField()
    value_change = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Net dollar amount added (positive) or de-obligated (negative)"
    )
    revised_completion_date = models.DateField(null=True, blank=True)
    scope_description = models.TextField(help_text="Description of changes in scope, specifications, or terms")
    justification = models.TextField()
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='approved_amendments'
    )
    is_executed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'defense_contract_amendments'
        ordering = ['-effective_date']
        unique_together = ('contract', 'amendment_number')

    def __str__(self):
        return f"{self.contract.contract_number} Mod {self.amendment_number} (${self.value_change:+,.2f})"


class ContractMilestone(models.Model):
    contract = models.ForeignKey(Contract, related_name='milestones', on_delete=models.CASCADE)
    milestone_code = models.CharField(max_length=30, help_text="e.g. CDR-MS-01 (Critical Design Review)")
    title = models.CharField(max_length=255)
    due_date = models.DateField()
    deliverable_description = models.TextField(help_text="Technical data package, hardware prototype, test report, etc.")
    associated_value = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(
        max_length=30,
        choices=MilestoneStatus.choices,
        default=MilestoneStatus.SCHEDULED
    )
    acceptance_date = models.DateField(null=True, blank=True)
    accepted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='accepted_milestones'
    )

    class Meta:
        db_table = 'defense_contract_milestones'
        ordering = ['due_date']

    def __str__(self):
        return f"{self.milestone_code}: {self.title} ({self.get_status_display()})"
