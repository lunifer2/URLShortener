from rest_framework import serializers
from .models import ShortURL, ClickEvent
from django.utils import timezone


class ShortURLSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source='owner.username')
    short_url = serializers.SerializerMethodField()
    short_key = serializers.CharField(required=False)

    class Meta:
        model = ShortURL
        fields = ['id', 'owner', 'original_url', 'short_key', 'short_url', 'custom_alias',
                  'title', 'created_at', 'expires_at', 'clicks']
        read_only_fields = ['clicks', 'created_at', 'owner'] # Removed 'short_key'

    def get_short_url(self, obj):
        request = self.context.get('request')
        if request is None:
            return obj.short_key
        host = request.get_host()
        scheme = 'https' if request.is_secure() else 'http'
        return f"{scheme}://{host}/{obj.short_key}"

    def validate_expires_at(self, value):
        if value and value <= timezone.now():
            raise serializers.ValidationError("Expiration must be in the future")
        return value


class ClickEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClickEvent
        fields = ['id', 'timestamp', 'referer', 'user_agent', 'ip_address']
        read_only_fields = fields
