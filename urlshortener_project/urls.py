"""
URL configuration for urlshortener_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
from Shortener import views as short_views
from Shortener.views_ui import home_redirect
from django.contrib.auth import views as auth_views 
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('Shortener.urls')),
    path('auth/', include('authentication.urls')),
    path('', home_redirect, name='home'),
    # Explicitly define login/logout paths to ensure template views are used
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    re_path(r'^(?P<short_key>[0-9A-Za-z]+)/$', short_views.redirect_view, name='redirect'),
]
