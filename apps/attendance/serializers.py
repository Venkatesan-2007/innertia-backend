from rest_framework import serializers
from .models import Violation


class ViolationSerializer(serializers.ModelSerializer):
    student_email = serializers.CharField(source='attendance.student.email', read_only=True)
    session_title = serializers.CharField(source='attendance.session.title', read_only=True)

    class Meta:
        model = Violation
        fields = [
            'id', 'attendance', 'student_email', 'session_title',
            'violation_type', 'severity', 'description', 'evidence',
            'is_reviewed', 'reviewed_by', 'review_notes', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ViolationReportSerializer(serializers.ModelSerializer):
    """For reporting violations from Electron app"""
    class Meta:
        model = Violation
        fields = [
            'violation_type', 'severity', 'description', 'evidence'
        ]


class FocusEventReportSerializer(serializers.Serializer):
    """For logging focus events from Electron app"""
    event_type = serializers.ChoiceField(
        choices=['FOCUS_LOST', 'FOCUS_REGAINED', 'TAB_SWITCH', 'WINDOW_SWITCH']
    )
    focus_before = serializers.IntegerField(min_value=0, max_value=100)
    focus_after = serializers.IntegerField(min_value=0, max_value=100)
    duration_unfocused = serializers.IntegerField(min_value=0)
    details = serializers.JSONField(required=False, default=dict)
