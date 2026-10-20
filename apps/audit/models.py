import hashlib
import json
from django.db import models
from django.conf import settings


class AuditAction(models.TextChoices):
    LOGIN = 'LOGIN', 'User Authentication Success'
    LOGOUT = 'LOGOUT', 'User Logout'
    LOGIN_FAILED = 'LOGIN_FAILED', 'Failed Authentication Attempt'
    CREATE = 'CREATE', 'Entity Created'
    UPDATE = 'UPDATE', 'Entity Modified'
    DELETE = 'DELETE', 'Entity Removed'
    STATUS_CHANGE = 'STATUS_CHANGE', 'Lifecycle Status Transition'
    APPROVE = 'APPROVE', 'Workflow Authorization Approved'
    REJECT = 'REJECT', 'Workflow Authorization Rejected'
    DISBURSE = 'DISBURSE', 'Treasury / DFAS Disbursement Executed'
    SECURITY_ALERT = 'SECURITY_ALERT', 'Security or Compliance Anomaly Flagged'


class AuditLog(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='audit_records'
    )
    username_cache = models.CharField(max_length=150, blank=True)
    action = models.CharField(max_length=30, choices=AuditAction.choices, db_index=True)
    entity_type = models.CharField(max_length=100, db_index=True)
    entity_id = models.CharField(max_length=100, blank=True)
    entity_repr = models.CharField(max_length=255, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)
    changes_json = models.JSONField(default=dict, blank=True)
    classification = models.CharField(max_length=30, default='CUI // CONTROLLED')
    sha256_hash = models.CharField(max_length=64, blank=True, help_text="Cryptographic tamper-evident hash")

    class Meta:
        db_table = 'defense_audit_logs'
        ordering = ['-timestamp']

    def __str__(self):
        return f"[{self.timestamp:%Y-%m-%d %H:%M:%S}] {self.action} on {self.entity_type}:{self.entity_id} by {self.username_cache}"

    def save(self, *args, **kwargs):
        if not self.sha256_hash:
            # Generate tamper-evident integrity hash
            raw_payload = f"{self.user_id}:{self.action}:{self.entity_type}:{self.entity_id}:{json.dumps(self.changes_json, sort_keys=True)}"
            self.sha256_hash = hashlib.sha256(raw_payload.encode('utf-8')).hexdigest()
        super().save(*args, **kwargs)

    @classmethod
    def log_event(cls, user=None, action=AuditAction.CREATE, entity_type='', entity_id='', entity_repr='', changes=None, request=None):
        ip = None
        ua = ''
        if request:
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip = x_forwarded_for.split(',')[0].strip()
            else:
                ip = request.META.get('REMOTE_ADDR')
            ua = request.META.get('HTTP_USER_AGENT', '')[:250]

        username = user.username if user and hasattr(user, 'username') else 'SYSTEM/ANONYMOUS'
        return cls.objects.create(
            user=user if user and user.is_authenticated else None,
            username_cache=username,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id),
            entity_repr=str(entity_repr)[:250],
            ip_address=ip,
            user_agent=ua,
            changes_json=changes or {}
        )
