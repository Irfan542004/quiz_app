"""
URL configuration for quiz_hub project.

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
# quiz_hub/urls.py

from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView # Import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from quiz_app import views as quiz_views # Add this import
urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include('users.urls')),
    # Create a simple home page for redirection after login/registration
    path('quiz/', include('quiz_app.urls')),
    path('', quiz_views.home_view, name='home'), # With this new one
]
# This tells Django to serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)