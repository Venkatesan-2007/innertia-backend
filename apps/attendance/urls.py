from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AttendanceViewSet

router = DefaultRouter()
router.register(r'', AttendanceViewSet, basename='attendance')

urlpatterns = [
    path('', include(router.urls)),
    path('focus-event/', AttendanceViewSet.as_view({'post': 'focus_event'})),
    path('violation/', AttendanceViewSet.as_view({'post': 'violation'})),
    path('session-report/', AttendanceViewSet.as_view({'get': 'session_report'})),
    path('my-report/', AttendanceViewSet.as_view({'get': 'my_report'})),
]
