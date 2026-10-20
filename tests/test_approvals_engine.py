from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.accounts.models import UserRole
from apps.approvals.models import ApprovalRequest, ApprovalStep, ApprovalStatus, ApprovalEntityType

User = get_user_model()


class ApprovalsEngineTestCase(TestCase):
    def setUp(self):
        self.officer1 = User.objects.create_user(username='officer1', password='password123', role=UserRole.PROCUREMENT_MANAGER)
        self.officer2 = User.objects.create_user(username='officer2', password='password123', role=UserRole.FINANCE_OFFICER)

    def test_approval_advancement_and_completion(self):
        req = ApprovalRequest.objects.create(
            entity_type=ApprovalEntityType.REQUISITION,
            entity_id=101,
            entity_identifier='REQ-2026-TEST',
            title='Test Multi-Level Approval',
            current_step=1,
            total_steps=2,
            status=ApprovalStatus.PENDING,
            requested_by=self.officer1
        )
        step1 = ApprovalStep.objects.create(
            request=req,
            step_number=1,
            step_name='Technical Review',
            required_role='PROCUREMENT_MANAGER'
        )
        step2 = ApprovalStep.objects.create(
            request=req,
            step_number=2,
            step_name='Finance Certification',
            required_role='FINANCE_OFFICER'
        )

        # Advance step 1
        req.advance_or_complete(approving_user=self.officer1, comments="Technical review passed")
        req.refresh_from_db()
        self.assertEqual(req.current_step, 2)
        self.assertEqual(req.status, ApprovalStatus.PENDING)

        step1.refresh_from_db()
        self.assertEqual(step1.decision, 'APPROVED')
        self.assertEqual(step1.actioned_by, self.officer1)

        # Advance step 2 (final step)
        req.advance_or_complete(approving_user=self.officer2, comments="Funds certified")
        req.refresh_from_db()
        self.assertEqual(req.status, ApprovalStatus.APPROVED)
        self.assertIsNotNone(req.final_decision_date)

    def test_approval_rejection(self):
        req = ApprovalRequest.objects.create(
            entity_type=ApprovalEntityType.CONTRACT,
            entity_id=202,
            entity_identifier='CONTRACT-TEST',
            title='Contract Award Review',
            current_step=1,
            total_steps=2,
            status=ApprovalStatus.PENDING
        )
        ApprovalStep.objects.create(request=req, step_number=1, step_name='Step 1')
        ApprovalStep.objects.create(request=req, step_number=2, step_name='Step 2')

        req.reject(rejecting_user=self.officer1, comments="Non-compliant proposal")
        req.refresh_from_db()
        self.assertEqual(req.status, ApprovalStatus.REJECTED)
        self.assertIsNotNone(req.final_decision_date)
