from rest_framework import serializers
from .models import Question, AIResponse, PromptCache


class AIResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIResponse
        fields = [
            'id', 'response_text', 'source_slides', 'faculty_notes_used',
            'syllabus_used', 'confidence_score', 'tokens_used',
            'response_time_ms', 'is_helpful', 'created_at'
        ]
        read_only_fields = [
            'id', 'response_text', 'source_slides', 'tokens_used',
            'response_time_ms', 'created_at'
        ]


class QuestionListSerializer(serializers.ModelSerializer):
    student_email = serializers.CharField(source='student.email', read_only=True)
    student_name = serializers.SerializerMethodField()
    has_response = serializers.SerializerMethodField()
    response = AIResponseSerializer(read_only=True)

    class Meta:
        model = Question
        fields = [
            'id', 'question_text', 'status', 'student_email', 'student_name',
            'slide_number', 'has_response', 'response', 'created_at'
        ]

    def get_student_name(self, obj):
        return f"{obj.student.first_name} {obj.student.last_name}"

    def get_has_response(self, obj):
        return hasattr(obj, 'response') and obj.response is not None


class QuestionDetailSerializer(serializers.ModelSerializer):
    student_email = serializers.CharField(source='student.email', read_only=True)
    student_name = serializers.SerializerMethodField()
    response = AIResponseSerializer(read_only=True)

    class Meta:
        model = Question
        fields = [
            'id', 'question_text', 'question_type', 'status',
            'student_email', 'student_name', 'slide_number', 'slide',
            'response', 'created_at'
        ]

    def get_student_name(self, obj):
        return f"{obj.student.first_name} {obj.student.last_name}"


class QuestionSubmitSerializer(serializers.Serializer):
    """Serializer for submitting a new question"""
    question_text = serializers.CharField(max_length=2000)
    question_type = serializers.CharField(
        max_length=50,
        default='GENERAL',
        required=False
    )
    slide_number = serializers.IntegerField(required=False, allow_null=True)
    session_id = serializers.CharField()

    def validate_question_text(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError(
                'Question must be at least 5 characters long.'
            )
        return value


class AnswerFeedbackSerializer(serializers.Serializer):
    """Serializer for feedback on AI response"""
    is_helpful = serializers.BooleanField()
