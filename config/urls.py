from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from apps.accounts import views as account_views
from apps.reports import views as report_views
from apps.contracts import views as contract_views
from apps.procurement import views as procurement_views
from apps.vendors import views as vendor_views
from apps.orders import views as order_views
from apps.invoices import views as invoice_views
from apps.payments import views as payment_views
from apps.approvals import views as approval_views
from apps.audit import views as audit_views
from apps.notifications import views as notif_views

urlpatterns = [
    # Administration
    path('admin/', admin.site.urls),

    # REST APIs & Swagger Documentation
    path('api/', include('apps.api.urls')),

    # Authentication & Profile
    path('login/', account_views.login_view, name='login'),
    path('accounts/login/', account_views.login_view, name='accounts_login'),
    path('logout/', account_views.logout_view, name='logout'),
    path('accounts/logout/', account_views.logout_view, name='accounts_logout'),
    path('profile/', account_views.profile_view, name='profile'),

    # Executive Dashboard
    path('', report_views.dashboard_view, name='dashboard'),
    path('dashboard/', report_views.dashboard_view, name='dashboard_alt'),

    # Contracts Management
    path('contracts/', contract_views.contract_list_view, name='contracts_list'),
    path('contracts/create/', contract_views.contract_create_view, name='contract_create'),
    path('contracts/<int:pk>/', contract_views.contract_detail_view, name='contract_detail'),
    path('contracts/<int:pk>/amendment/', contract_views.contract_add_amendment_view, name='contract_add_amendment'),

    # Procurement Planning & Requisitions
    path('procurement/plans/', procurement_views.procurement_plans_view, name='procurement_plans'),
    path('procurement/requisitions/', procurement_views.requisitions_list_view, name='requisitions_list'),
    path('procurement/requisitions/create/', procurement_views.requisition_create_view, name='requisition_create'),
    path('procurement/requisitions/<int:pk>/', procurement_views.requisition_detail_view, name='requisition_detail'),
    path('procurement/solicitations/', procurement_views.solicitations_list_view, name='solicitations_list'),
    path('procurement/solicitations/<int:pk>/', procurement_views.solicitation_detail_view, name='solicitation_detail'),
    path('procurement/solicitations/<int:pk>/submit-bid/', procurement_views.submit_bid_proposal_view, name='submit_bid_proposal'),

    # Defense Vendor Management
    path('vendors/', vendor_views.vendors_list_view, name='vendors_list'),
    path('vendors/register/', vendor_views.vendor_register_view, name='vendor_register'),
    path('vendors/<int:pk>/', vendor_views.vendor_detail_view, name='vendor_detail'),
    path('vendors/<int:pk>/evaluate/', vendor_views.vendor_evaluation_create_view, name='vendor_evaluation_create'),

    # Purchase Orders & Material Receiving (DD250)
    path('orders/', order_views.orders_list_view, name='orders_list'),
    path('orders/create/', order_views.order_create_view, name='order_create'),
    path('orders/<int:pk>/', order_views.order_detail_view, name='order_detail'),
    path('orders/<int:pk>/receiving-report/', order_views.receiving_report_create_view, name='receiving_report_create'),

    # Invoices & 3-Way Matching
    path('invoices/', invoice_views.invoices_list_view, name='invoices_list'),
    path('invoices/create/', invoice_views.invoice_create_view, name='invoice_create'),
    path('invoices/<int:pk>/', invoice_views.invoice_detail_view, name='invoice_detail'),

    # Payments & Budget Ledger
    path('payments/', payment_views.payments_list_view, name='payments_list'),
    path('payments/voucher/<int:invoice_id>/', payment_views.payment_voucher_create_view, name='payment_voucher_create'),
    path('payments/budget/', payment_views.budget_ledger_view, name='budget_ledger'),

    # Multi-Level Approvals
    path('approvals/', approval_views.approvals_list_view, name='approvals_list'),
    path('approvals/<int:pk>/action/', approval_views.approval_action_view, name='approval_action'),

    # Compliance & DCAA Audit Trail
    path('audit/', audit_views.audit_logs_list_view, name='audit_logs_list'),
    path('audit/export/csv/', audit_views.audit_export_csv, name='audit_export_csv'),

    # Reports & Analytics Hub
    path('reports/hub/', report_views.reports_hub_view, name='reports_hub'),
    path('reports/export/contracts/', report_views.export_contracts_csv, name='export_contracts_csv'),
    path('reports/export/invoices/', report_views.export_invoices_csv, name='export_invoices_csv'),

    # In-App Notifications
    path('notifications/', notif_views.notifications_list_view, name='notifications_list'),
    path('notifications/<int:pk>/read/', notif_views.notification_read_view, name='notification_read'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
