from rest_framework import serializers
from .models import StudentNote, NoteSyncLog


class NoteSyncLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = NoteSyncLog
        fields = ['id', 'status', 'device', 'error_message', 'synced_at']


class StudentNoteSerializer(serializers.ModelSerializer):
    student_email = serializers.CharField(source='student.email', read_only=True)
    slide_title = serializers.CharField(source='slide.title', read_only=True, allow_null=True)
    sync_logs = NoteSyncLogSerializer(many=True, read_only=True)

    class Meta:
        model = StudentNote
        fields = [
            'id', 'title', 'content', 'student_email', 'slide_number',
            'slide_title', 'is_synced', 'last_synced_at', 'sync_logs',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'student_email', 'is_synced', 'last_synced_at', 'created_at']


class StudentNoteCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentNote
        fields = ['title', 'content', 'slide_number']

    def create(self, validated_data):
        validated_data['student'] = self.context['request'].user
        validated_data['session_id'] = self.context.get('session_id')
        return super().create(validated_data)


class NoteBulkSyncSerializer(serializers.Serializer):
    """Serializer for bulk note sync from Electron app"""
    notes = StudentNoteCreateUpdateSerializer(many=True)
    device = serializers.CharField(max_length=50)

    def validate_notes(self, value):
        if not value:
            raise serializers.ValidationError('At least one note is required.')
        return value
