from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import AIDViewSet

router = DefaultRouter()
router.register(r'', AIDViewSet, basename='ai')

urlpatterns = [
    path('question/ask/', AIDViewSet.as_view({'post': 'ask_question'})),
    path('question/get/', AIDViewSet.as_view({'get': 'get_question'})),
    path('questions/session/', AIDViewSet.as_view({'get': 'session_questions'})),
    path('feedback/', AIDViewSet.as_view({'post': 'feedback'})),
    path('cache/rebuild/', AIDViewSet.as_view({'post': 'rebuild_cache'})),
]
