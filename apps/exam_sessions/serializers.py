from rest_framework import serializers
from .models import Session, SessionAttendance, FocusEvent


class FocusEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = FocusEvent
        fields = [
            'id', 'event_type', 'focus_before', 'focus_after',
            'duration_unfocused', 'details', 'created_at'
        ]


class SessionAttendanceSerializer(serializers.ModelSerializer):
    student_email = serializers.CharField(source='student.email', read_only=True)
    student_name = serializers.SerializerMethodField()
    focus_events = FocusEventSerializer(many=True, read_only=True)

    class Meta:
        model = SessionAttendance
        fields = [
            'id', 'student', 'student_email', 'student_name',
            'total_focus_time', 'total_session_time', 'focus_percentage',
            'is_present', 'violation_count', 'joined_at', 'active_at',
            'focus_events'
        ]
        read_only_fields = ['id', 'focus_percentage', 'is_present']

    def get_student_name(self, obj):
        return f"{obj.student.first_name} {obj.student.last_name}"


class SessionListSerializer(serializers.ModelSerializer):
    faculty_name = serializers.SerializerMethodField()
    attendee_count = serializers.SerializerMethodField()
    present_count = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = [
            'id', 'title', 'session_type', 'status', 'faculty_name',
            'scheduled_start', 'scheduled_end', 'attendee_count', 'present_count',
            'max_students', 'current_slide_index'
        ]

    def get_faculty_name(self, obj):
        return f"{obj.faculty.first_name} {obj.faculty.last_name}"

    def get_attendee_count(self, obj):
        return obj.attendances.count()

    def get_present_count(self, obj):
        return obj.attendances.filter(is_present=True).count()


class SessionDetailSerializer(serializers.ModelSerializer):
    faculty_name = serializers.SerializerMethodField()
    college_name = serializers.CharField(source='college.name', read_only=True)
    content_title = serializers.CharField(source='content.title', read_only=True)
    attendances = SessionAttendanceSerializer(many=True, read_only=True)
    slide_count = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = [
            'id', 'title', 'description', 'session_type', 'status',
            'faculty', 'faculty_name', 'college', 'college_name',
            'content', 'content_title', 'scheduled_start', 'scheduled_end',
            'actual_start', 'actual_end', 'max_students', 'current_slide_index',
            'enable_focus_detection', 'focus_threshold', 'violation_limit',
            'allow_notes', 'allow_doubt_clearing', 'is_recording',
            'attendances', 'slide_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'faculty', 'college', 'created_at', 'updated_at']

    def get_faculty_name(self, obj):
        return f"{obj.faculty.first_name} {obj.faculty.last_name}"

    def get_slide_count(self, obj):
        return obj.content.slides.count() if obj.content else 0


class SessionCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = [
            'title', 'description', 'session_type', 'college', 'content',
            'scheduled_start', 'scheduled_end', 'max_students',
            'enable_focus_detection', 'focus_threshold', 'violation_limit',
            'allow_notes', 'allow_doubt_clearing'
        ]

    def validate(self, attrs):
        if attrs['scheduled_start'] >= attrs['scheduled_end']:
            raise serializers.ValidationError('End time must be after start time.')
        return attrs

    def create(self, validated_data):
        validated_data['faculty'] = self.context['request'].user
        return super().create(validated_data)


class SessionStartEndSerializer(serializers.Serializer):
    """Serializer for starting/ending sessions"""
    pass


class SessionSlideSerializer(serializers.ModelSerializer):
    slides = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = ['current_slide_index', 'slides']

    def get_slides(self, obj):
        if obj.content:
            from apps.content.serializers import SlideSerializer
            return SlideSerializer(
                obj.content.slides.all(),
                many=True
            ).data
        return []
