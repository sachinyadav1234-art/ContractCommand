from django.contrib import admin
from .models import ProcurementPlan, PurchaseRequisition, RequisitionItem, Solicitation, BidProposal


class RequisitionItemInline(admin.TabularInline):
    model = RequisitionItem
    extra = 1
    readonly_fields = ('estimated_total',)


@admin.register(ProcurementPlan)
class ProcurementPlanAdmin(admin.ModelAdmin):
    list_display = ('plan_number', 'title', 'fiscal_year', 'agency_branch', 'estimated_budget', 'approved_budget', 'status')
    list_filter = ('fiscal_year', 'status', 'agency_branch')
    search_fields = ('plan_number', 'title', 'agency_branch')


@admin.register(PurchaseRequisition)
class PurchaseRequisitionAdmin(admin.ModelAdmin):
    list_display = ('requisition_number', 'title', 'department_or_unit', 'priority', 'estimated_cost', 'required_delivery_date', 'status')
    list_filter = ('status', 'priority', 'department_or_unit')
    search_fields = ('requisition_number', 'title', 'accounting_code')
    inlines = [RequisitionItemInline]


@admin.register(Solicitation)
class SolicitationAdmin(admin.ModelAdmin):
    list_display = ('solicitation_number', 'title', 'solicitation_type', 'set_aside_type', 'classification_required', 'issue_date', 'closing_date', 'status')
    list_filter = ('solicitation_type', 'set_aside_type', 'classification_required', 'status')
    search_fields = ('solicitation_number', 'title', 'naics_code')


@admin.register(BidProposal)
class BidProposalAdmin(admin.ModelAdmin):
    list_display = ('solicitation', 'vendor', 'proposed_amount', 'total_evaluation_score', 'status', 'submission_date')
    list_filter = ('status', 'submission_date')
    search_fields = ('solicitation__solicitation_number', 'vendor__legal_name', 'proposal_reference')
