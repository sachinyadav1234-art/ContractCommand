from django.db import models
from django.conf import settings


class NotificationLevel(models.TextChoices):
    INFO = 'INFO', 'Information'
    SUCCESS = 'SUCCESS', 'Success'
    WARNING = 'WARNING', 'Warning / Notice'
    DANGER = 'DANGER', 'Critical / Urgent'


class Notification(models.Model):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='notifications',
        on_delete=models.CASCADE
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    level = models.CharField(
        max_length=20,
        choices=NotificationLevel.choices,
        default=NotificationLevel.INFO
    )
    link_url = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'defense_notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.level}] {self.title} -> {self.recipient.username}"

    @classmethod
    def send(cls, recipient, title, message, level=NotificationLevel.INFO, link_url=''):
        return cls.objects.create(
            recipient=recipient,
            title=title,
            message=message,
            level=level,
            link_url=link_url
        )
