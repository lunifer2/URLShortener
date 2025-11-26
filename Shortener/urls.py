from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ShortURLViewSet, RegisterView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views_ui import short_list, short_edit, short_delete, ShortURLCreateView

router = DefaultRouter()
router.register(r'short-urls', ShortURLViewSet, basename='shorturl')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/register/', RegisterView.as_view(), name='register'),
]

urlpatterns += [
    path('my/', short_list, name='short_list'),
    path('my/create/', ShortURLCreateView.as_view(), name='short_create'),
    path('my/<int:pk>/edit/', short_edit, name='short_edit'),
    path('my/<int:pk>/delete/', short_delete, name='short_delete'),
]
