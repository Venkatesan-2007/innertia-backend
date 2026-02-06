from django.urls import path
from .views import AnalyticsViewSet

urlpatterns = [
    path('faculty/sessions/', AnalyticsViewSet.as_view({'get': 'faculty_sessions'})),
    path('faculty/students/', AnalyticsViewSet.as_view({'get': 'faculty_students'})),
    path('faculty/violations/', AnalyticsViewSet.as_view({'get': 'faculty_violations'})),
    path('faculty/ai-usage/', AnalyticsViewSet.as_view({'get': 'faculty_ai_usage'})),
    path('admin/overview/', AnalyticsViewSet.as_view({'get': 'admin_overview'})),
    path('admin/attendance-trends/', AnalyticsViewSet.as_view({'get': 'admin_attendance_trends'})),
    path('admin/anonymous-trends/', AnalyticsViewSet.as_view({'get': 'admin_anonymous_trends'})),
]
