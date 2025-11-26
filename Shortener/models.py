from django.conf import settings
from django.db import models
from django.utils import timezone

User = settings.AUTH_USER_MODEL


class ShortURL(models.Model):
    created_by = models.ForeignKey(User, related_name='short_urls', on_delete=models.CASCADE)
    original_url = models.URLField(max_length=2048)
    short_key = models.CharField(max_length=64, unique=True, db_index=True,blank=True)
    custom_alias = models.BooleanField(default=False)
    title = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    clicks = models.PositiveBigIntegerField(default=0)

    class Meta:
        ordering = ['-created_at']

    def is_expired(self):
        return self.expires_at and timezone.now() > self.expires_at

    def __str__(self):
        return f"{self.short_key} -> {self.original_url}"


class ClickEvent(models.Model):
    short_url = models.ForeignKey(ShortURL, related_name='click_events', on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    referer = models.CharField(max_length=2048, blank=True)
    user_agent = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['short_url']),
        ]
