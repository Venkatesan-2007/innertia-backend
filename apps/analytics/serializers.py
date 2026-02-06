from rest_framework import serializers
from .models import SessionAnalytics, WebsiteUserActivity


class SessionAnalyticsSerializer(serializers.ModelSerializer):
    session_title = serializers.CharField(source='session.title', read_only=True)

    class Meta:
        model = SessionAnalytics
        fields = [
            'id', 'session_title', 'total_students_scheduled',
            'total_students_attended', 'attendance_percentage',
            'average_focus_time', 'average_violations',
            'total_questions_asked', 'total_ai_responses',
            'updated_at'
        ]


class WebsiteUserActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = WebsiteUserActivity
        fields = [
            'id', 'date', 'role', 'login_count', 'session_count',
            'total_focus_time', 'average_violations', 'total_questions_asked'
        ]
