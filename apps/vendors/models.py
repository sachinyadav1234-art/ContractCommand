from django.db import models
from django.conf import settings
from decimal import Decimal


class VendorStatus(models.TextChoices):
    PENDING_REVIEW = 'PENDING_REVIEW', 'Pending Compliance Review'
    ACTIVE_CLEARED = 'ACTIVE_CLEARED', 'Active / Cleared'
    PROBATION = 'PROBATION', 'Conditional / Probation'
    SUSPENDED = 'SUSPENDED', 'Suspended'
    DEBARRED = 'DEBARRED', 'Debarred / Ineligible'


class BusinessType(models.TextChoices):
    LARGE_PRIME = 'LARGE_PRIME', 'Large Prime Defense Contractor'
    SMALL_BUSINESS = 'SMALL_BUSINESS', 'Small Business'
    SDVOSB = 'SDVOSB', 'Service-Disabled Veteran-Owned Small Business'
    VOSB = 'VOSB', 'Veteran-Owned Small Business'
    WOSB = 'WOSB', 'Women-Owned Small Business'
    SDB_8A = 'SDB_8A', 'Small Disadvantaged Business (8a)'
    HUBZONE = 'HUBZONE', 'HUBZone Certified Enterprise'


class CMMCOverallLevel(models.TextChoices):
    NOT_CERTIFIED = 'NONE', 'Not Certified'
    LEVEL_1 = 'LEVEL_1', 'CMMC Level 1 (Foundational - FCI)'
    LEVEL_2 = 'LEVEL_2', 'CMMC Level 2 (Advanced - CUI / NIST SP 800-171)'
    LEVEL_3 = 'LEVEL_3', 'CMMC Level 3 (Expert - NIST SP 800-172)'


class Vendor(models.Model):
    legal_name = models.CharField(max_length=255, unique=True, help_text="Official legal registered corporate name")
    dba_name = models.CharField(max_length=255, blank=True, help_text="Doing Business As (if applicable)")
    cage_code = models.CharField(
        max_length=10,
        unique=True,
        help_text="Commercial and Government Entity (CAGE) Code (5 alphanumeric characters)"
    )
    uei = models.CharField(
        max_length=12,
        unique=True,
        verbose_name="SAM.gov UEI",
        help_text="SAM.gov Unique Entity Identifier (12 characters)"
    )
    duns_number = models.CharField(max_length=15, blank=True, help_text="Data Universal Numbering System (DUNS)")
    tax_id = models.CharField(max_length=30, blank=True, help_text="Federal Employer Identification Number (FEIN/EIN)")
    business_type = models.CharField(
        max_length=30,
        choices=BusinessType.choices,
        default=BusinessType.LARGE_PRIME
    )
    facility_clearance = models.CharField(
        max_length=30,
        choices=[
            ('UNCLASSIFIED', 'Unclassified'),
            ('CONFIDENTIAL', 'Confidential'),
            ('SECRET', 'Secret (FCL)'),
            ('TOP_SECRET', 'Top Secret (FCL)'),
            ('TOP_SECRET_SCI', 'Top Secret / SCI (FCL)'),
        ],
        default='UNCLASSIFIED',
        help_text="Defense Counterintelligence and Security Agency (DCSA) Facility Security Clearance"
    )
    cmmc_level = models.CharField(
        max_length=20,
        choices=CMMCOverallLevel.choices,
        default=CMMCOverallLevel.LEVEL_2,
        verbose_name="CMMC Cybersecurity Level"
    )
    is_itar_registered = models.BooleanField(
        default=True,
        verbose_name="ITAR Registered",
        help_text="International Traffic in Arms Regulations registration with DDTC"
    )
    naics_codes = models.CharField(
        max_length=255,
        default="336411, 541330, 541715",
        help_text="Primary NAICS codes (comma-separated, e.g., 336411 Aircraft Mfg, 541330 Engineering)"
    )
    primary_contact_name = models.CharField(max_length=150)
    primary_contact_email = models.EmailField()
    primary_contact_phone = models.CharField(max_length=40)
    address_line1 = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=50)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default="United States")

    capabilities_statement = models.TextField(
        blank=True,
        help_text="Overview of defense manufacturing, aerospace engineering, R&D, or cyber capabilities."
    )
    status = models.CharField(
        max_length=30,
        choices=VendorStatus.choices,
        default=VendorStatus.ACTIVE_CLEARED
    )
    debarred_reason = models.TextField(blank=True, help_text="FAR 9.4 debarment or suspension rationale")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'defense_vendors'
        ordering = ['legal_name']

    def __str__(self):
        return f"{self.legal_name} [CAGE: {self.cage_code}]"

    @property
    def average_cpars_rating(self):
        evals = self.evaluations.all()
        if not evals.exists():
            return None
        scores = [e.overall_score for e in evals]
        return round(sum(scores) / len(scores), 2)


class VendorEvaluation(models.Model):
    RATING_CHOICES = [
        (1, '1 - Unsatisfactory'),
        (2, '2 - Marginal'),
        (3, '3 - Satisfactory'),
        (4, '4 - Very Good'),
        (5, '5 - Exceptional'),
    ]

    vendor = models.ForeignKey(Vendor, related_name='evaluations', on_delete=models.CASCADE)
    contract = models.ForeignKey(
        'contracts.Contract',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='vendor_evaluations'
    )
    evaluation_period_start = models.DateField()
    evaluation_period_end = models.DateField()
    quality_rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, default=4)
    schedule_rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, default=4)
    cost_control_rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, default=3)
    management_rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, default=4)
    regulatory_compliance_rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, default=5)
    overall_score = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal('4.00'))
    evaluator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='conducted_evaluations'
    )
    evaluator_notes = models.TextField(help_text="Detailed CPARS narrative justifying ratings")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'defense_vendor_evaluations'
        ordering = ['-evaluation_period_end']

    def save(self, *args, **kwargs):
        ratings = [
            self.quality_rating,
            self.schedule_rating,
            self.cost_control_rating,
            self.management_rating,
            self.regulatory_compliance_rating
        ]
        self.overall_score = Decimal(str(round(sum(ratings) / len(ratings), 2)))
        super().save(*args, **kwargs)

    def __str__(self):
        return f"CPARS: {self.vendor.cage_code} - Score: {self.overall_score} ({self.evaluation_period_end})"


class DocumentType(models.TextChoices):
    CAPABILITY_BRIEF = 'CAPABILITY_BRIEF', 'Defense Capability Briefing'
    SECURITY_ACCREDITATION = 'SECURITY_ACCREDITATION', 'DCSA Facility Clearance Letter'
    ISO_AS9100 = 'ISO_AS9100', 'AS9100D / ISO 9001 Quality Certificate'
    SAM_REGISTRATION = 'SAM_REGISTRATION', 'SAM.gov Active Registration Extract'
    TAX_W9 = 'TAX_W9', 'IRS Form W-9 / Tax ID Verification'
    CYBER_CMMC = 'CYBER_CMMC', 'CMMC 2.0 Assessment Verification'
    OTHER = 'OTHER', 'Other Compliance Document'


class VendorDocument(models.Model):
    vendor = models.ForeignKey(Vendor, related_name='documents', on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    doc_type = models.CharField(max_length=40, choices=DocumentType.choices, default=DocumentType.CAPABILITY_BRIEF)
    document_file = models.FileField(upload_to='vendor_documents/', blank=True, null=True)
    external_url = models.URLField(blank=True, help_text="Secure DoD document repository URL or e-vault link")
    expiration_date = models.DateField(null=True, blank=True)
    is_verified = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'defense_vendor_documents'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.vendor.cage_code} - {self.title} ({self.get_doc_type_display()})"
