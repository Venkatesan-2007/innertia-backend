"""
URL Configuration for innertia project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # API endpoints
    path('api/auth/', include('apps.accounts.urls')),
    path('api/sessions/', include('apps.exam_sessions.urls')),
    path('api/attendance/', include('apps.attendance.urls')),
    path('api/content/', include('apps.content.urls')),
    path('api/notes/', include('apps.notes.urls')),
    path('api/ai/', include('apps.ai.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
]

# Media files
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
