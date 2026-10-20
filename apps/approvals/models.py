from django.db import models
from django.conf import settings
from django.utils import timezone


class ApprovalEntityType(models.TextChoices):
    REQUISITION = 'REQUISITION', 'Purchase Requisition'
    SOLICITATION = 'SOLICITATION', 'RFP / Solicitation Award'
    CONTRACT = 'CONTRACT', 'Defense Contract Award'
    AMENDMENT = 'AMENDMENT', 'Contract Modification / Amendment'
    PURCHASE_ORDER = 'PURCHASE_ORDER', 'Purchase Order'
    INVOICE = 'INVOICE', 'Vendor Invoice'


class ApprovalStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending Multi-Level Approval'
    APPROVED = 'APPROVED', 'Approved & Authorized'
    REJECTED = 'REJECTED', 'Disapproved / Rejected'
    RETURNED = 'RETURNED', 'Returned for Revision'


class UrgencyLevel(models.TextChoices):
    ROUTINE = 'ROUTINE', 'Routine'
    PRIORITY = 'PRIORITY', 'Priority'
    URGENT = 'URGENT', 'Flash / Urgent Operational Need'


class ApprovalRequest(models.Model):
    entity_type = models.CharField(max_length=40, choices=ApprovalEntityType.choices)
    entity_id = models.PositiveIntegerField(help_text="Primary key of referenced entity")
    entity_identifier = models.CharField(max_length=100, help_text="e.g. REQ-2026-0412, FA8650-26-C-1042")
    title = models.CharField(max_length=255)
    urgency = models.CharField(max_length=20, choices=UrgencyLevel.choices, default=UrgencyLevel.ROUTINE)
    current_step = models.PositiveIntegerField(default=1)
    total_steps = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=30, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING)
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='requested_approvals'
    )
    final_decision_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'defense_approval_requests'
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_entity_type_display()}] {self.entity_identifier} - Step {self.current_step}/{self.total_steps} ({self.get_status_display()})"

    def advance_or_complete(self, approving_user, comments="Approved"):
        """Approves the current step. If final step, marks the entire request approved."""
        current_step_obj = self.steps.filter(step_number=self.current_step).first()
        if current_step_obj:
            current_step_obj.decision = 'APPROVED'
            current_step_obj.actioned_by = approving_user
            current_step_obj.comments = comments
            current_step_obj.actioned_at = timezone.now()
            current_step_obj.save()

        if self.current_step >= self.total_steps:
            self.status = ApprovalStatus.APPROVED
            self.final_decision_date = timezone.now()
            self.save(update_fields=['status', 'final_decision_date'])
        else:
            self.current_step += 1
            self.save(update_fields=['current_step'])

    def reject(self, rejecting_user, comments="Rejected"):
        """Rejects the approval request."""
        current_step_obj = self.steps.filter(step_number=self.current_step).first()
        if current_step_obj:
            current_step_obj.decision = 'REJECTED'
            current_step_obj.actioned_by = rejecting_user
            current_step_obj.comments = comments
            current_step_obj.actioned_at = timezone.now()
            current_step_obj.save()

        self.status = ApprovalStatus.REJECTED
        self.final_decision_date = timezone.now()
        self.save(update_fields=['status', 'final_decision_date'])


class ApprovalStep(models.Model):
    DECISION_CHOICES = [
        ('PENDING', 'Pending Decision'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Disapproved'),
        ('RETURNED', 'Returned for Revision'),
    ]

    request = models.ForeignKey(ApprovalRequest, related_name='steps', on_delete=models.CASCADE)
    step_number = models.PositiveIntegerField(default=1)
    step_name = models.CharField(max_length=150, help_text="e.g. Technical Director Review, Legal Counsel, Comptroller")
    required_role = models.CharField(max_length=50, default='CONTRACT_MANAGER')
    assigned_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='assigned_approval_steps'
    )
    decision = models.CharField(max_length=20, choices=DECISION_CHOICES, default='PENDING')
    comments = models.TextField(blank=True)
    actioned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='actioned_approval_steps'
    )
    actioned_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'defense_approval_steps'
        ordering = ['step_number']
        unique_together = ('request', 'step_number')

    def __str__(self):
        return f"{self.request.entity_identifier} - Step {self.step_number}: {self.step_name}"
