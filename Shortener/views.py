from rest_framework import viewsets, status, generics, permissions, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404, redirect, render
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from .models import ShortURL, ClickEvent
from .serializers import ShortURLSerializer, ClickEventSerializer
import secrets
import string

ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase


def random_key(length=6):
    return ''.join(secrets.choice(ALPHABET) for _ in range(length))


# base62 encoder used as fallback
ALPHABET_BASE62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(ALPHABET_BASE62)


def base62_encode(num: int) -> str:
    if num == 0:
        return ALPHABET_BASE62[0]
    arr = []
    while num:
        num, rem = divmod(num, BASE)
        arr.append(ALPHABET_BASE62[rem])
    return ''.join(reversed(arr))


class ShortURLViewSet(viewsets.ModelViewSet):
    queryset = ShortURL.objects.all()
    serializer_class = ShortURLSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        if user and user.is_authenticated:
            return ShortURL.objects.filter(created_by=user)
        return ShortURL.objects.none()

    @action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def clicks(self, request, pk=None):
        short = self.get_object()
        events = short.click_events.order_by('-timestamp')[:100]
        serializer = ClickEventSerializer(events, many=True)
        return Response(serializer.data)


# Helper to extract IP
from django.http import Http404


def get_client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


# Public redirect view

def redirect_view(request, short_key):
    try:
        short = ShortURL.objects.get(short_key=short_key)
    except ShortURL.DoesNotExist:
        return render(request, 'shortener/redirect_error.html', status=404)

    if short.is_expired():
        return render(request, 'shortener/redirect_error.html', {'message': 'Short URL expired'}, status=404)

    ShortURL.objects.filter(pk=short.pk).update(clicks=F('clicks') + 1)

    ClickEvent.objects.create(
        short_url=short,
        referer=request.META.get('HTTP_REFERER', '')[:2048],
        user_agent=request.META.get('HTTP_USER_AGENT', '')[:1000],
        ip_address=get_client_ip(request),
    )

    return redirect(short.original_url)


# Registration view
from django.contrib.auth import get_user_model


User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email'),
            password=validated_data['password']
        )
        return user


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
