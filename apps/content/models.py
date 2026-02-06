from django.db import models
from django.contrib.auth import get_user_model
from pgvector.django import VectorField
from uuid import uuid4

User = get_user_model()


class Content(models.Model):
    CONTENT_TYPE_CHOICES = (
        ('PPT', 'PowerPoint'),
        ('PDF', 'PDF Document'),
        ('IMAGE_SET', 'Image Set'),
    )

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES)

    # Owner
    faculty = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='uploaded_content'
    )
    college = models.ForeignKey(
        'accounts.College',
        on_delete=models.CASCADE,
        related_name='content'
    )

    # File info
    file = models.FileField(upload_to='content/%Y/%m/%d/')
    file_size = models.BigIntegerField()  # bytes
    mime_type = models.CharField(max_length=50)

    # Parsing status
    total_slides = models.IntegerField(default=0)
    is_parsed = models.BooleanField(default=False)
    parse_error = models.TextField(null=True, blank=True)

    # Faculty notes
    notes = models.TextField(blank=True)

    # Metadata
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-uploaded_at']
        indexes = [
            models.Index(fields=['faculty']),
            models.Index(fields=['college']),
        ]

    def __str__(self):
        return self.title


class Slide(models.Model):
    content = models.ForeignKey(
        Content,
        on_delete=models.CASCADE,
        related_name='slides'
    )
    slide_number = models.IntegerField()

    # Content
    title = models.CharField(max_length=255, blank=True)
    text_content = models.TextField()  # Extracted text

    # Visual assets
    thumbnail_url = models.URLField(null=True, blank=True)
    slide_image_url = models.URLField(null=True, blank=True)

    # Faculty notes per slide
    faculty_notes = models.TextField(blank=True)

    # Embedding for semantic search
    embedding = VectorField(dimensions=1536, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('content', 'slide_number')
        ordering = ['slide_number']
        indexes = [
            models.Index(fields=['content', 'slide_number']),
        ]

    def __str__(self):
        return f"Slide {self.slide_number}: {self.title}"
