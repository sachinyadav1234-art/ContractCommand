from django.contrib import admin
from .models import Vendor, VendorEvaluation, VendorDocument


class VendorDocumentInline(admin.TabularInline):
    model = VendorDocument
    extra = 1


class VendorEvaluationInline(admin.StackedInline):
    model = VendorEvaluation
    extra = 0
    readonly_fields = ('overall_score', 'created_at')


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ('legal_name', 'cage_code', 'uei', 'business_type', 'facility_clearance', 'cmmc_level', 'status', 'is_itar_registered')
    list_filter = ('status', 'business_type', 'facility_clearance', 'cmmc_level', 'is_itar_registered')
    search_fields = ('legal_name', 'cage_code', 'uei', 'duns_number', 'primary_contact_name', 'primary_contact_email')
    inlines = [VendorDocumentInline, VendorEvaluationInline]


@admin.register(VendorEvaluation)
class VendorEvaluationAdmin(admin.ModelAdmin):
    list_display = ('vendor', 'contract', 'overall_score', 'evaluation_period_end', 'evaluator')
    list_filter = ('overall_score', 'evaluation_period_end')
    search_fields = ('vendor__legal_name', 'vendor__cage_code', 'evaluator_notes')
    readonly_fields = ('overall_score', 'created_at')


@admin.register(VendorDocument)
class VendorDocumentAdmin(admin.ModelAdmin):
    list_display = ('vendor', 'title', 'doc_type', 'expiration_date', 'is_verified', 'uploaded_at')
    list_filter = ('doc_type', 'is_verified')
    search_fields = ('vendor__legal_name', 'title')
