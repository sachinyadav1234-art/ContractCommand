from django.contrib import admin
from .models import Contract, ContractLineItem, ContractAmendment, ContractMilestone


class ContractLineItemInline(admin.TabularInline):
    model = ContractLineItem
    extra = 1
    readonly_fields = ('total_price',)


class ContractAmendmentInline(admin.TabularInline):
    model = ContractAmendment
    extra = 0


class ContractMilestoneInline(admin.TabularInline):
    model = ContractMilestone
    extra = 0


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ('contract_number', 'title', 'contract_type', 'vendor', 'total_contract_value', 'obligated_amount', 'paid_amount', 'effective_date', 'status')
    list_filter = ('contract_type', 'status', 'security_classification', 'effective_date')
    search_fields = ('contract_number', 'title', 'vendor__legal_name', 'vendor__cage_code')
    inlines = [ContractLineItemInline, ContractAmendmentInline, ContractMilestoneInline]
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ContractLineItem)
class ContractLineItemAdmin(admin.ModelAdmin):
    list_display = ('contract', 'clin_number', 'title', 'quantity', 'unit_of_measure', 'unit_price', 'total_price', 'is_funded')
    list_filter = ('clin_type', 'is_funded')
    search_fields = ('contract__contract_number', 'clin_number', 'title')


@admin.register(ContractAmendment)
class ContractAmendmentAdmin(admin.ModelAdmin):
    list_display = ('contract', 'amendment_number', 'amendment_type', 'effective_date', 'value_change', 'is_executed')
    list_filter = ('amendment_type', 'is_executed')
    search_fields = ('contract__contract_number', 'amendment_number')


@admin.register(ContractMilestone)
class ContractMilestoneAdmin(admin.ModelAdmin):
    list_display = ('contract', 'milestone_code', 'title', 'due_date', 'associated_value', 'status', 'acceptance_date')
    list_filter = ('status', 'due_date')
    search_fields = ('contract__contract_number', 'milestone_code', 'title')
