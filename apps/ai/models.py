from django.db import models
from django.contrib.auth import get_user_model
from pgvector.django import VectorField
from uuid import uuid4

User = get_user_model()


class Question(models.Model):
    QUESTION_STATUS = (
        ('PENDING', 'Pending'),
        ('ANSWERED', 'Answered'),
        ('FAILED', 'Failed'),
    )

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    session = models.ForeignKey(
        'exam_sessions.Session',
        on_delete=models.CASCADE,
        related_name='student_questions'
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    question_text = models.TextField()
    question_type = models.CharField(max_length=50, default='GENERAL')

    # Context
    slide = models.ForeignKey(
        'content.Slide',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='questions'
    )
    slide_number = models.IntegerField(null=True, blank=True)

    # Status
    status = models.CharField(
        max_length=20,
        choices=QUESTION_STATUS,
        default='PENDING'
    )

    # Embedding for semantic search
    embedding = VectorField(dimensions=1536, null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session', 'status']),
        ]

    def __str__(self):
        return f"Q: {self.question_text[:50]}... by {self.student.email}"


class AIResponse(models.Model):
    question = models.OneToOneField(
        Question,
        on_delete=models.CASCADE,
        related_name='response'
    )
    response_text = models.TextField()

    # Source attribution
    source_slides = models.JSONField(
        default=list,
        help_text="List of slide numbers used in response"
    )
    faculty_notes_used = models.BooleanField(default=False)
    syllabus_used = models.BooleanField(default=False)

    # Quality score
    confidence_score = models.FloatField(default=0.0)

    # Monitoring
    openai_model = models.CharField(max_length=50, default='gpt-3.5-turbo')
    tokens_used = models.IntegerField(null=True, blank=True)
    response_time_ms = models.IntegerField(null=True, blank=True)

    # Feedback
    is_helpful = models.BooleanField(null=True, blank=True)
    feedback_count = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"A: {self.response_text[:50]}..."


class PromptCache(models.Model):
    """Cache for preprocessed content to avoid repeated API calls"""
    session = models.ForeignKey(
        'exam_sessions.Session',
        on_delete=models.CASCADE,
        related_name='prompt_caches'
    )
    cache_key = models.CharField(max_length=255, unique=True)

    # Preprocessed content
    combined_slide_text = models.TextField()
    faculty_notes_summary = models.TextField(blank=True)
    syllabus_text = models.TextField(blank=True)

    # Cache validity
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['cache_key']),
        ]

    def __str__(self):
        return f"Cache: {self.cache_key}"
