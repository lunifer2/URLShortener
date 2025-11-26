from django.contrib import admin
from .models import ShortURL, ClickEvent


@admin.register(ShortURL)
class ShortURLAdmin(admin.ModelAdmin):
    list_display = ('short_key', 'original_url', 'created_by', 'clicks', 'created_at', 'expires_at')
    search_fields = ('short_key', 'original_url', 'created_by__username')


@admin.register(ClickEvent)
class ClickEventAdmin(admin.ModelAdmin):
    list_display = ('short_url', 'timestamp', 'ip_address')
    list_filter = ('timestamp',)
