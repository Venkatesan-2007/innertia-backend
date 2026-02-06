from django.db import models
from django.contrib.auth import get_user_model
from pgvector.django import VectorField
from uuid import uuid4

User = get_user_model()


class StudentNote(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    session = models.ForeignKey(
        'exam_sessions.Session',
        on_delete=models.CASCADE,
        related_name='student_notes'
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notes'
    )

    # Content
    title = models.CharField(max_length=255)
    content = models.TextField()  # Markdown format

    # References
    slide = models.ForeignKey(
        'content.Slide',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notes'
    )
    slide_number = models.IntegerField(null=True, blank=True)

    # Sync tracking
    is_synced = models.BooleanField(default=False)
    last_synced_at = models.DateTimeField(null=True, blank=True)

    # Embedding for search
    embedding = VectorField(dimensions=1536, null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session', 'student']),
        ]

    def __str__(self):
        return f"Note: {self.title} - {self.student.email}"


class NoteSyncLog(models.Model):
    note = models.ForeignKey(
        StudentNote,
        on_delete=models.CASCADE,
        related_name='sync_logs'
    )
    status = models.CharField(
        max_length=20,
        choices=[('SUCCESS', 'Success'), ('FAILED', 'Failed')]
    )
    device = models.CharField(max_length=50)  # browser, electron, mobile, etc.
    error_message = models.TextField(null=True, blank=True)
    synced_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-synced_at']

    def __str__(self):
        return f"Sync: {self.note.title} - {self.status}"
