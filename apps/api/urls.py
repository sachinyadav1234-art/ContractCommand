from django.urls import path, include
from rest_framework.routers import DefaultRouter
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

from .views import (
    UserViewSet, VendorViewSet, VendorEvaluationViewSet,
    ProcurementPlanViewSet, PurchaseRequisitionViewSet, SolicitationViewSet, BidProposalViewSet,
    ContractViewSet, PurchaseOrderViewSet, ReceivingReportViewSet,
    InvoiceViewSet, PaymentVoucherViewSet, BudgetLedgerViewSet,
    ApprovalRequestViewSet, NotificationViewSet, AuditLogViewSet,
    DashboardStatsView
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'vendors', VendorViewSet, basename='vendor')
router.register(r'vendor-evaluations', VendorEvaluationViewSet, basename='vendor-evaluation')
router.register(r'procurement-plans', ProcurementPlanViewSet, basename='procurement-plan')
router.register(r'requisitions', PurchaseRequisitionViewSet, basename='requisition')
router.register(r'solicitations', SolicitationViewSet, basename='solicitation')
router.register(r'proposals', BidProposalViewSet, basename='proposal')
router.register(r'contracts', ContractViewSet, basename='contract')
router.register(r'orders', PurchaseOrderViewSet, basename='order')
router.register(r'receiving-reports', ReceivingReportViewSet, basename='receiving-report')
router.register(r'invoices', InvoiceViewSet, basename='invoice')
router.register(r'payments', PaymentVoucherViewSet, basename='payment')
router.register(r'budget-ledger', BudgetLedgerViewSet, basename='budget-ledger')
router.register(r'approvals', ApprovalRequestViewSet, basename='approval')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'audit-logs', AuditLogViewSet, basename='audit-log')

urlpatterns = [
    path('dashboard/stats/', DashboardStatsView.as_view(), name='api-dashboard-stats'),
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    path('', include(router.urls)),
]
