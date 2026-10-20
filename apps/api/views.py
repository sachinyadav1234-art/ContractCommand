from decimal import Decimal
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend

from apps.accounts.models import User, UserRole
from apps.accounts.permissions import (
    IsAdminUserRole,
    IsProcurementOrAdmin,
    IsContractManagerOrAdmin,
    IsFinanceOrAdmin,
    IsAuditorOrAdmin,
    IsVendorOrInternal
)
from apps.vendors.models import Vendor, VendorEvaluation, VendorDocument
from apps.procurement.models import ProcurementPlan, PurchaseRequisition, Solicitation, BidProposal
from apps.contracts.models import Contract, ContractLineItem, ContractAmendment, ContractMilestone
from apps.orders.models import PurchaseOrder, ReceivingReport
from apps.invoices.models import Invoice, InvoiceStatus, ThreeWayMatchStatus
from apps.payments.models import PaymentVoucher, BudgetLedger, PaymentStatus
from apps.approvals.models import ApprovalRequest, ApprovalStep, ApprovalStatus
from apps.notifications.models import Notification
from apps.audit.models import AuditLog, AuditAction

from .serializers import (
    UserSummarySerializer,
    VendorSerializer, VendorEvaluationSerializer, VendorDocumentSerializer,
    ProcurementPlanSerializer, PurchaseRequisitionSerializer,
    SolicitationSerializer, BidProposalSerializer,
    ContractSerializer, ContractLineItemSerializer, ContractAmendmentSerializer, ContractMilestoneSerializer,
    PurchaseOrderSerializer, ReceivingReportSerializer,
    InvoiceSerializer,
    PaymentVoucherSerializer, BudgetLedgerSerializer,
    ApprovalRequestSerializer, ApprovalStepSerializer,
    NotificationSerializer,
    AuditLogSerializer
)


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSummarySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['username', 'first_name', 'last_name', 'email', 'agency_or_branch', 'role']


class VendorViewSet(viewsets.ModelViewSet):
    queryset = Vendor.objects.all()
    serializer_class = VendorSerializer
    permission_classes = [permissions.IsAuthenticated, IsVendorOrInternal]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'business_type', 'facility_clearance', 'cmmc_level', 'is_itar_registered']
    search_fields = ['legal_name', 'cage_code', 'uei', 'primary_contact_name', 'naics_codes']
    ordering_fields = ['legal_name', 'created_at', 'status']

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == UserRole.VENDOR and user.vendor:
            return Vendor.objects.filter(id=user.vendor_id)
        return Vendor.objects.all()


class VendorEvaluationViewSet(viewsets.ModelViewSet):
    queryset = VendorEvaluation.objects.all()
    serializer_class = VendorEvaluationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['vendor', 'contract', 'overall_score']
    ordering_fields = ['overall_score', 'evaluation_period_end']

    def perform_create(self, serializer):
        serializer.save(evaluator=self.request.user)


class ProcurementPlanViewSet(viewsets.ModelViewSet):
    queryset = ProcurementPlan.objects.all()
    serializer_class = ProcurementPlanSerializer
    permission_classes = [permissions.IsAuthenticated, IsProcurementOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['fiscal_year', 'status', 'agency_branch', 'target_quarter']
    search_fields = ['plan_number', 'title', 'strategy_summary']


class PurchaseRequisitionViewSet(viewsets.ModelViewSet):
    queryset = PurchaseRequisition.objects.all()
    serializer_class = PurchaseRequisitionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'department_or_unit']
    search_fields = ['requisition_number', 'title', 'accounting_code']
    ordering_fields = ['created_at', 'estimated_cost', 'priority']

    def perform_create(self, serializer):
        serializer.save(requestor=self.request.user)


class SolicitationViewSet(viewsets.ModelViewSet):
    queryset = Solicitation.objects.all()
    serializer_class = SolicitationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'solicitation_type', 'set_aside_type', 'classification_required']
    search_fields = ['solicitation_number', 'title', 'naics_code']
    ordering_fields = ['issue_date', 'closing_date']


class BidProposalViewSet(viewsets.ModelViewSet):
    queryset = BidProposal.objects.all()
    serializer_class = BidProposalSerializer
    permission_classes = [permissions.IsAuthenticated, IsVendorOrInternal]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['solicitation', 'vendor', 'status']
    search_fields = ['proposal_reference', 'vendor__legal_name']

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == UserRole.VENDOR and user.vendor:
            return BidProposal.objects.filter(vendor=user.vendor)
        return BidProposal.objects.all()


class ContractViewSet(viewsets.ModelViewSet):
    queryset = Contract.objects.all()
    serializer_class = ContractSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'contract_type', 'security_classification', 'vendor']
    search_fields = ['contract_number', 'title', 'vendor__legal_name', 'vendor__cage_code']
    ordering_fields = ['effective_date', 'total_contract_value', 'status']

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == UserRole.VENDOR and user.vendor:
            return Contract.objects.filter(vendor=user.vendor)
        return Contract.objects.all()

    @action(detail=True, methods=['post'], permission_classes=[IsContractManagerOrAdmin])
    def set_status(self, request, pk=None):
        contract = self.get_object()
        new_status = request.data.get('status')
        if not new_status:
            return Response({'error': 'status field required'}, status=status.HTTP_400_BAD_REQUEST)
        old_status = contract.status
        contract.status = new_status
        contract.save(update_fields=['status'])
        AuditLog.log_event(
            user=request.user,
            action=AuditAction.STATUS_CHANGE,
            entity_type='Contract',
            entity_id=contract.id,
            entity_repr=f"Contract {contract.contract_number} status changed {old_status} -> {new_status}",
            changes={'old_status': old_status, 'new_status': new_status},
            request=request
        )
        return Response({'status': f'Contract status updated to {new_status}'})


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.all()
    serializer_class = PurchaseOrderSerializer
    permission_classes = [permissions.IsAuthenticated, IsVendorOrInternal]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'contract', 'vendor', 'fob_point']
    search_fields = ['po_number', 'contract__contract_number', 'vendor__legal_name']

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == UserRole.VENDOR and user.vendor:
            return PurchaseOrder.objects.filter(vendor=user.vendor)
        return PurchaseOrder.objects.all()


class ReceivingReportViewSet(viewsets.ModelViewSet):
    queryset = ReceivingReport.objects.all()
    serializer_class = ReceivingReportSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['purchase_order', 'conforms_to_spec']
    search_fields = ['report_number', 'purchase_order__po_number', 'inspection_location']

    def perform_create(self, serializer):
        serializer.save(inspector_officer=self.request.user)


class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    permission_classes = [permissions.IsAuthenticated, IsVendorOrInternal]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'three_way_match_status', 'contract', 'vendor']
    search_fields = ['invoice_number', 'contract__contract_number', 'vendor__legal_name', 'wawf_tracking_id']
    ordering_fields = ['invoice_date', 'due_date', 'amount_billed']

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == UserRole.VENDOR and user.vendor:
            return Invoice.objects.filter(vendor=user.vendor)
        return Invoice.objects.all()

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def run_match(self, request, pk=None):
        invoice = self.get_object()
        match_passed = invoice.run_three_way_match()
        AuditLog.log_event(
            user=request.user,
            action=AuditAction.UPDATE,
            entity_type='Invoice',
            entity_id=invoice.id,
            entity_repr=f"3-Way Match Executed for Invoice {invoice.invoice_number} (Status: {invoice.three_way_match_status})",
            changes={'match_passed': match_passed, 'variance_amount': str(invoice.variance_amount)},
            request=request
        )
        return Response({
            'success': match_passed,
            'three_way_match_status': invoice.three_way_match_status,
            'variance_amount': invoice.variance_amount,
            'variance_details': invoice.variance_details
        })

    @action(detail=True, methods=['post'], permission_classes=[IsFinanceOrAdmin])
    def approve_for_payment(self, request, pk=None):
        invoice = self.get_object()
        invoice.status = InvoiceStatus.APPROVED_FOR_PAYMENT
        invoice.approved_by = request.user
        invoice.save(update_fields=['status', 'approved_by'])
        AuditLog.log_event(
            user=request.user,
            action=AuditAction.APPROVE,
            entity_type='Invoice',
            entity_id=invoice.id,
            entity_repr=f"Invoice {invoice.invoice_number} Approved for DFAS Payment",
            request=request
        )
        return Response({'status': 'Invoice approved for payment'})


class PaymentVoucherViewSet(viewsets.ModelViewSet):
    queryset = PaymentVoucher.objects.all()
    serializer_class = PaymentVoucherSerializer
    permission_classes = [permissions.IsAuthenticated, IsFinanceOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'payment_method', 'invoice__contract']
    search_fields = ['voucher_number', 'trace_number', 'invoice__invoice_number']

    @action(detail=True, methods=['post'], permission_classes=[IsFinanceOrAdmin])
    def disburse(self, request, pk=None):
        voucher = self.get_object()
        voucher.record_disbursement(authorized_user=request.user)
        AuditLog.log_event(
            user=request.user,
            action=AuditAction.DISBURSE,
            entity_type='PaymentVoucher',
            entity_id=voucher.id,
            entity_repr=f"Disbursement of ${voucher.amount:,.2f} recorded under {voucher.voucher_number}",
            request=request
        )
        return Response({'status': 'Payment voucher successfully disbursed'})


class BudgetLedgerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BudgetLedger.objects.all()
    serializer_class = BudgetLedgerSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['fiscal_year', 'agency_component']
    search_fields = ['account_code', 'title']


class ApprovalRequestViewSet(viewsets.ModelViewSet):
    queryset = ApprovalRequest.objects.all()
    serializer_class = ApprovalRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'entity_type', 'urgency']
    search_fields = ['entity_identifier', 'title']

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def advance(self, request, pk=None):
        approval = self.get_object()
        comments = request.data.get('comments', 'Approved by authority')
        approval.advance_or_complete(approving_user=request.user, comments=comments)
        AuditLog.log_event(
            user=request.user,
            action=AuditAction.APPROVE,
            entity_type='ApprovalRequest',
            entity_id=approval.id,
            entity_repr=f"Approval Step Advanced for {approval.entity_identifier} (Status: {approval.status})",
            changes={'step': approval.current_step, 'comments': comments},
            request=request
        )
        return Response({
            'status': approval.status,
            'current_step': approval.current_step,
            'total_steps': approval.total_steps
        })

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def reject(self, request, pk=None):
        approval = self.get_object()
        comments = request.data.get('comments', 'Disapproved')
        approval.reject(rejecting_user=request.user, comments=comments)
        AuditLog.log_event(
            user=request.user,
            action=AuditAction.REJECT,
            entity_type='ApprovalRequest',
            entity_id=approval.id,
            entity_repr=f"Approval Request Rejected for {approval.entity_identifier}",
            changes={'comments': comments},
            request=request
        )
        return Response({'status': approval.status})


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.save(update_fields=['is_read'])
        return Response({'status': 'Notification marked as read'})


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsAuditorOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['action', 'entity_type', 'classification']
    search_fields = ['username_cache', 'entity_type', 'entity_id', 'entity_repr', 'ip_address']
    ordering_fields = ['timestamp']


class DashboardStatsView(APIView):
    """Provides high-level KPI and analytics payload for defense dashboard."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        contracts_qs = Contract.objects.all()
        if user.role == UserRole.VENDOR and user.vendor:
            contracts_qs = contracts_qs.filter(vendor=user.vendor)

        total_contracts = contracts_qs.count()
        active_contracts = contracts_qs.filter(status='ACTIVE').count()
        total_contract_value = contracts_qs.aggregate(val=Sum('total_contract_value'))['val'] or Decimal('0.00')
        total_obligated = contracts_qs.aggregate(val=Sum('obligated_amount'))['val'] or Decimal('0.00')
        total_paid = contracts_qs.aggregate(val=Sum('paid_amount'))['val'] or Decimal('0.00')

        pending_approvals = ApprovalRequest.objects.filter(status=ApprovalStatus.PENDING).count()
        active_vendors = Vendor.objects.filter(status='ACTIVE_CLEARED').count()
        pending_invoices = Invoice.objects.filter(status=InvoiceStatus.SUBMITTED).count()
        variance_invoices = Invoice.objects.filter(three_way_match_status=ThreeWayMatchStatus.VARIANCE_DETECTED).count()

        # Contract types distribution
        contract_types = contracts_qs.values('contract_type').annotate(count=Count('id'), total_val=Sum('total_contract_value'))

        # Spend by Vendor
        top_vendors = contracts_qs.values('vendor__legal_name', 'vendor__cage_code').annotate(
            total_spend=Sum('paid_amount'),
            total_value=Sum('total_contract_value')
        ).order_by('-total_spend')[:5]

        # Recent activities
        recent_audits = AuditLog.objects.all()[:8]
        recent_audit_data = [
            {
                'timestamp': a.timestamp.strftime('%Y-%m-%d %H:%M'),
                'action': a.get_action_display(),
                'user': a.username_cache,
                'entity': f"{a.entity_type} {a.entity_id}",
                'details': a.entity_repr
            }
            for a in recent_audits
        ]

        return Response({
            'total_contracts': total_contracts,
            'active_contracts': active_contracts,
            'total_contract_value': float(total_contract_value),
            'total_obligated': float(total_obligated),
            'total_paid': float(total_paid),
            'remaining_balance': float(total_obligated - total_paid),
            'pending_approvals': pending_approvals,
            'active_vendors': active_vendors,
            'pending_invoices': pending_invoices,
            'variance_invoices': variance_invoices,
            'contract_types': list(contract_types),
            'top_vendors': list(top_vendors),
            'recent_activity': recent_audit_data,
        })
