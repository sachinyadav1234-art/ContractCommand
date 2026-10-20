from django.contrib import admin
from .models import ApprovalRequest, ApprovalStep


class ApprovalStepInline(admin.TabularInline):
    model = ApprovalStep
    extra = 0


@admin.register(ApprovalRequest)
class ApprovalRequestAdmin(admin.ModelAdmin):
    list_display = ('entity_identifier', 'entity_type', 'title', 'urgency', 'current_step', 'total_steps', 'status', 'created_at')
    list_filter = ('entity_type', 'status', 'urgency')
    search_fields = ('entity_identifier', 'title')
    inlines = [ApprovalStepInline]


@admin.register(ApprovalStep)
class ApprovalStepAdmin(admin.ModelAdmin):
    list_display = ('request', 'step_number', 'step_name', 'required_role', 'decision', 'actioned_by', 'actioned_at')
    list_filter = ('decision', 'required_role')
    search_fields = ('request__entity_identifier', 'step_name')
