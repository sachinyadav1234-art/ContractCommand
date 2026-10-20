from rest_framework import serializers
from apps.accounts.models import User
from apps.vendors.models import Vendor, VendorEvaluation, VendorDocument
from apps.procurement.models import ProcurementPlan, PurchaseRequisition, RequisitionItem, Solicitation, BidProposal
from apps.contracts.models import Contract, ContractLineItem, ContractAmendment, ContractMilestone
from apps.orders.models import PurchaseOrder, POLineItem, ReceivingReport
from apps.invoices.models import Invoice, InvoiceLineItem
from apps.payments.models import PaymentVoucher, BudgetLedger
from apps.approvals.models import ApprovalRequest, ApprovalStep
from apps.notifications.models import Notification
from apps.audit.models import AuditLog


class UserSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'role', 'clearance_level', 'agency_or_branch', 'rank_or_title']


class VendorDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = VendorDocument
        fields = '__all__'


class VendorEvaluationSerializer(serializers.ModelSerializer):
    evaluator_name = serializers.ReadOnlyField(source='evaluator.get_full_name')

    class Meta:
        model = VendorEvaluation
        fields = '__all__'


class VendorSerializer(serializers.ModelSerializer):
    average_cpars_rating = serializers.ReadOnlyField()
    evaluations = VendorEvaluationSerializer(many=True, read_only=True)
    documents = VendorDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = Vendor
        fields = '__all__'


class RequisitionItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = RequisitionItem
        fields = '__all__'


class PurchaseRequisitionSerializer(serializers.ModelSerializer):
    items = RequisitionItemSerializer(many=True, read_only=True)
    requestor_name = serializers.ReadOnlyField(source='requestor.get_full_name')

    class Meta:
        model = PurchaseRequisition
        fields = '__all__'


class ProcurementPlanSerializer(serializers.ModelSerializer):
    requisitions = PurchaseRequisitionSerializer(many=True, read_only=True)

    class Meta:
        model = ProcurementPlan
        fields = '__all__'


class BidProposalSerializer(serializers.ModelSerializer):
    vendor_name = serializers.ReadOnlyField(source='vendor.legal_name')
    vendor_cage = serializers.ReadOnlyField(source='vendor.cage_code')

    class Meta:
        model = BidProposal
        fields = '__all__'


class SolicitationSerializer(serializers.ModelSerializer):
    proposals = BidProposalSerializer(many=True, read_only=True)
    contracting_officer_name = serializers.ReadOnlyField(source='contracting_officer.get_full_name')

    class Meta:
        model = Solicitation
        fields = '__all__'


class ContractLineItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContractLineItem
        fields = '__all__'


class ContractAmendmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContractAmendment
        fields = '__all__'


class ContractMilestoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContractMilestone
        fields = '__all__'


class ContractSerializer(serializers.ModelSerializer):
    vendor_name = serializers.ReadOnlyField(source='vendor.legal_name')
    vendor_cage = serializers.ReadOnlyField(source='vendor.cage_code')
    co_name = serializers.ReadOnlyField(source='contracting_officer.get_full_name')
    pm_name = serializers.ReadOnlyField(source='program_manager.get_full_name')
    clins = ContractLineItemSerializer(many=True, read_only=True)
    amendments = ContractAmendmentSerializer(many=True, read_only=True)
    milestones = ContractMilestoneSerializer(many=True, read_only=True)
    remaining_ceiling = serializers.ReadOnlyField()
    remaining_unpaid_obligation = serializers.ReadOnlyField()
    burn_rate_percent = serializers.ReadOnlyField()

    class Meta:
        model = Contract
        fields = '__all__'


class POLineItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = POLineItem
        fields = '__all__'


class ReceivingReportSerializer(serializers.ModelSerializer):
    inspector_name = serializers.ReadOnlyField(source='inspector_officer.get_full_name')

    class Meta:
        model = ReceivingReport
        fields = '__all__'


class PurchaseOrderSerializer(serializers.ModelSerializer):
    vendor_name = serializers.ReadOnlyField(source='vendor.legal_name')
    contract_number = serializers.ReadOnlyField(source='contract.contract_number')
    items = POLineItemSerializer(many=True, read_only=True)
    receiving_reports = ReceivingReportSerializer(many=True, read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = '__all__'


class InvoiceLineItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceLineItem
        fields = '__all__'


class InvoiceSerializer(serializers.ModelSerializer):
    vendor_name = serializers.ReadOnlyField(source='vendor.legal_name')
    contract_number = serializers.ReadOnlyField(source='contract.contract_number')
    po_number = serializers.ReadOnlyField(source='purchase_order.po_number')
    items = InvoiceLineItemSerializer(many=True, read_only=True)

    class Meta:
        model = Invoice
        fields = '__all__'


class PaymentVoucherSerializer(serializers.ModelSerializer):
    invoice_number = serializers.ReadOnlyField(source='invoice.invoice_number')
    vendor_name = serializers.ReadOnlyField(source='invoice.vendor.legal_name')
    contract_number = serializers.ReadOnlyField(source='invoice.contract.contract_number')

    class Meta:
        model = PaymentVoucher
        fields = '__all__'


class BudgetLedgerSerializer(serializers.ModelSerializer):
    unobligated_balance = serializers.ReadOnlyField()
    undisbursed_balance = serializers.ReadOnlyField()
    execution_rate_percent = serializers.ReadOnlyField()

    class Meta:
        model = BudgetLedger
        fields = '__all__'


class ApprovalStepSerializer(serializers.ModelSerializer):
    actioned_by_name = serializers.ReadOnlyField(source='actioned_by.get_full_name')

    class Meta:
        model = ApprovalStep
        fields = '__all__'


class ApprovalRequestSerializer(serializers.ModelSerializer):
    steps = ApprovalStepSerializer(many=True, read_only=True)
    requested_by_name = serializers.ReadOnlyField(source='requested_by.get_full_name')

    class Meta:
        model = ApprovalRequest
        fields = '__all__'


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = '__all__'
