from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'action', 'entity_type', 'entity_id', 'username_cache', 'ip_address', 'classification')
    list_filter = ('action', 'entity_type', 'classification', 'timestamp')
    search_fields = ('username_cache', 'entity_type', 'entity_id', 'entity_repr', 'ip_address')
    readonly_fields = ('timestamp', 'user', 'username_cache', 'action', 'entity_type', 'entity_id', 'entity_repr', 'ip_address', 'user_agent', 'changes_json', 'classification', 'sha256_hash')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False
