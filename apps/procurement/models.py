from django.db import models
from django.conf import settings
from decimal import Decimal


class PlanStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    SUBMITTED = 'SUBMITTED', 'Submitted for Branch Approval'
    APPROVED = 'APPROVED', 'Approved / Funded'
    ACTIVE = 'ACTIVE', 'Active Procurement'
    COMPLETED = 'COMPLETED', 'Completed'
    CANCELLED = 'CANCELLED', 'Cancelled'


class RequisitionPriority(models.TextChoices):
    ROUTINE = 'ROUTINE', 'Routine (Priority 05-15)'
    PRIORITY = 'PRIORITY', 'High Priority (Priority 02-04)'
    URGENT_OPERATIONAL_NEED = 'URGENT', 'Urgent Operational Need (UON / Priority 01)'


class RequisitionStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    PENDING_APPROVAL = 'PENDING_APPROVAL', 'Pending Leadership Approval'
    APPROVED = 'APPROVED', 'Approved for Solicitation'
    REJECTED = 'REJECTED', 'Returned / Disapproved'
    SOLICITATION_ISSUED = 'SOLICITATION_ISSUED', 'Solicitation Issued'
    CLOSED = 'CLOSED', 'Fulfilled & Closed'


class SolicitationType(models.TextChoices):
    RFP = 'RFP', 'Request for Proposal (FAR Part 15)'
    RFQ = 'RFQ', 'Request for Quotation (FAR Part 13)'
    IFB = 'IFB', 'Invitation for Bids (FAR Part 14)'
    IDIQ = 'IDIQ', 'Indefinite Delivery / Indefinite Quantity (FAR 16.5)'
    OTA = 'OTA', 'Other Transaction Authority (10 U.S.C. 4022)'


class SetAsideType(models.TextChoices):
    FULL_AND_OPEN = 'NONE', 'Full and Open Competition (Unrestricted)'
    SMALL_BUSINESS = 'SMALL_BUSINESS', 'Total Small Business Set-Aside'
    SDVOSB = 'SDVOSB', 'Service-Disabled Veteran-Owned Set-Aside'
    WOSB = 'WOSB', 'Women-Owned Small Business Set-Aside'
    SDB_8A = 'SDB_8A', '8(a) Business Development Program Direct/Competitive'
    HUBZONE = 'HUBZONE', 'HUBZone Set-Aside'


class SolicitationStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft SOW / Prep'
    PUBLISHED = 'PUBLISHED', 'Published / Open for Proposals'
    EVALUATION = 'EVALUATION', 'Under Source Selection Evaluation'
    AWARDED = 'AWARDED', 'Contract Awarded'
    CANCELLED = 'CANCELLED', 'Cancelled'


class ProposalStatus(models.TextChoices):
    SUBMITTED = 'SUBMITTED', 'Submitted'
    UNDER_REVIEW = 'UNDER_REVIEW', 'Under Technical & Cost Review'
    SHORTLISTED = 'SHORTLISTED', 'Competitive Range / Shortlisted'
    SELECTED_FOR_AWARD = 'SELECTED_FOR_AWARD', 'Selected for Contract Award'
    REJECTED = 'REJECTED', 'Unsuccessful Offeror'


class ProcurementPlan(models.Model):
    plan_number = models.CharField(max_length=50, unique=True, help_text="e.g. PP-FY26-AFMC-001")
    title = models.CharField(max_length=255)
    fiscal_year = models.PositiveIntegerField(default=2026)
    agency_branch = models.CharField(
        max_length=150,
        default="Air Force Materiel Command (AFMC)",
        help_text="Service branch, commands, or defense agency"
    )
    estimated_budget = models.DecimalField(max_digits=16, decimal_places=2)
    approved_budget = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0.00'))
    strategy_summary = models.TextField(help_text="Acquisition strategy, risk management, and competitive approach")
    target_quarter = models.CharField(
        max_length=10,
        choices=[('Q1', 'FY Q1'), ('Q2', 'FY Q2'), ('Q3', 'FY Q3'), ('Q4', 'FY Q4')],
        default='Q1'
    )
    status = models.CharField(max_length=30, choices=PlanStatus.choices, default=PlanStatus.DRAFT)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='procurement_plans'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'defense_procurement_plans'
        ordering = ['-fiscal_year', 'plan_number']

    def __str__(self):
        return f"{self.plan_number}: {self.title} (FY{self.fiscal_year})"


class PurchaseRequisition(models.Model):
    requisition_number = models.CharField(max_length=50, unique=True, help_text="e.g. REQ-2026-0412")
    plan = models.ForeignKey(
        ProcurementPlan,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='requisitions'
    )
    title = models.CharField(max_length=255)
    department_or_unit = models.CharField(max_length=150, default="Space Systems Command / Tactical Cyber Div")
    requestor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='requisitions'
    )
    priority = models.CharField(
        max_length=30,
        choices=RequisitionPriority.choices,
        default=RequisitionPriority.ROUTINE
    )
    estimated_cost = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0.00'))
    accounting_code = models.CharField(
        max_length=100,
        default="57-26-3600-25-1104",
        help_text="Defense Accounting Line of Effort / ACRN / Line of Accounting (LOA)"
    )
    justification = models.TextField(help_text="Mission operational need statement and justification")
    required_delivery_date = models.DateField()
    status = models.CharField(
        max_length=30,
        choices=RequisitionStatus.choices,
        default=RequisitionStatus.DRAFT
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'defense_purchase_requisitions'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.requisition_number}: {self.title}"

    def recalculate_estimated_cost(self):
        total = sum(item.estimated_total for item in self.items.all())
        self.estimated_cost = total
        self.save(update_fields=['estimated_cost'])


class RequisitionItem(models.Model):
    requisition = models.ForeignKey(PurchaseRequisition, related_name='items', on_delete=models.CASCADE)
    item_number = models.PositiveIntegerField(default=1)
    part_number = models.CharField(max_length=100, blank=True, help_text="NSN (National Stock Number) or MFR Part #")
    description = models.TextField()
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_of_measure = models.CharField(max_length=20, default='EA')
    estimated_unit_price = models.DecimalField(max_digits=14, decimal_places=2)
    estimated_total = models.DecimalField(max_digits=16, decimal_places=2)

    class Meta:
        db_table = 'defense_requisition_items'
        ordering = ['item_number']

    def save(self, *args, **kwargs):
        self.estimated_total = self.quantity * self.estimated_unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Item #{self.item_number} - {self.description[:40]}"


class Solicitation(models.Model):
    solicitation_number = models.CharField(max_length=50, unique=True, help_text="e.g. W911QX-26-R-0045")
    requisition = models.ForeignKey(
        PurchaseRequisition,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='solicitations'
    )
    title = models.CharField(max_length=255)
    solicitation_type = models.CharField(
        max_length=20,
        choices=SolicitationType.choices,
        default=SolicitationType.RFP
    )
    set_aside_type = models.CharField(
        max_length=30,
        choices=SetAsideType.choices,
        default=SetAsideType.FULL_AND_OPEN
    )
    classification_required = models.CharField(
        max_length=30,
        choices=[
            ('UNCLASSIFIED', 'Unclassified'),
            ('CONFIDENTIAL', 'Confidential'),
            ('SECRET', 'Secret'),
            ('TOP_SECRET', 'Top Secret'),
            ('TOP_SECRET_SCI', 'Top Secret / SCI'),
        ],
        default='UNCLASSIFIED'
    )
    naics_code = models.CharField(max_length=30, default="336411")
    issue_date = models.DateField()
    closing_date = models.DateTimeField()
    statement_of_work = models.TextField(help_text="Detailed Statement of Work (SOW) / Performance Work Statement (PWS)")
    evaluation_criteria = models.TextField(help_text="Section M - Evaluation Factors for Award (e.g. Best Value Tradeoff)")
    contracting_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='solicitations'
    )
    status = models.CharField(
        max_length=30,
        choices=SolicitationStatus.choices,
        default=SolicitationStatus.DRAFT
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'defense_solicitations'
        ordering = ['-issue_date']

    def __str__(self):
        return f"{self.solicitation_number}: {self.title}"


class BidProposal(models.Model):
    solicitation = models.ForeignKey(Solicitation, related_name='proposals', on_delete=models.CASCADE)
    vendor = models.ForeignKey('vendors.Vendor', related_name='proposals', on_delete=models.CASCADE)
    proposal_reference = models.CharField(max_length=60, help_text="Vendor internal reference (e.g. APEX-PR-2026-99)")
    proposed_amount = models.DecimalField(max_digits=16, decimal_places=2)
    technical_proposal_summary = models.TextField(help_text="Executive summary of technical approach and system architecture")
    compliance_certification = models.BooleanField(
        default=True,
        help_text="Certifies FAR/DFARS compliance, Section 889 compliance, and clean debarment status"
    )
    submission_date = models.DateTimeField(auto_now_add=True)
    technical_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    past_performance_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    price_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    total_evaluation_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    status = models.CharField(
        max_length=30,
        choices=ProposalStatus.choices,
        default=ProposalStatus.SUBMITTED
    )
    evaluator_notes = models.TextField(blank=True, help_text="Source Selection Evaluation Board (SSEB) findings")

    class Meta:
        db_table = 'defense_bid_proposals'
        ordering = ['-submission_date']

    def __str__(self):
        return f"{self.vendor.cage_code} - {self.solicitation.solicitation_number} (${self.proposed_amount:,.2f})"
