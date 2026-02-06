from django.db import models
from django.contrib.auth import get_user_model
from uuid import uuid4
from django.utils import timezone

User = get_user_model()


class Session(models.Model):
    SESSION_TYPE_CHOICES = (
        ('EXAM', 'Exam'),
        ('CLASS', 'Class'),
        ('LAB', 'Lab'),
    )

    SESSION_STATUS_CHOICES = (
        ('DRAFT', 'Draft'),
        ('SCHEDULED', 'Scheduled'),
        ('ACTIVE', 'Active'),
        ('ENDED', 'Ended'),
    )

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    session_type = models.CharField(max_length=20, choices=SESSION_TYPE_CHOICES)
    status = models.CharField(
        max_length=20,
        choices=SESSION_STATUS_CHOICES,
        default='DRAFT'
    )

    # Faculty who created the session
    faculty = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_sessions'
    )

    # College
    college = models.ForeignKey(
        'accounts.College',
        on_delete=models.CASCADE,
        related_name='sessions'
    )

    # Content reference (PPT/PDF)
    content = models.ForeignKey(
        'content.Content',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sessions'
    )

    # Timing
    scheduled_start = models.DateTimeField()
    scheduled_end = models.DateTimeField()
    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)

    # Settings
    max_students = models.IntegerField(default=100)
    current_slide_index = models.IntegerField(default=0)

    # Exam mode settings
    enable_focus_detection = models.BooleanField(default=True)
    focus_threshold = models.IntegerField(default=80)  # % (80% focus = present)
    violation_limit = models.IntegerField(default=5)
    allow_notes = models.BooleanField(default=True)
    allow_doubt_clearing = models.BooleanField(default=True)

    # Recording
    is_recording = models.BooleanField(default=False)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['faculty']),
            models.Index(fields=['status']),
            models.Index(fields=['college']),
        ]

    def __str__(self):
        return f"{self.title} ({self.session_type})"

    def is_active_now(self):
        """Check if session is currently active"""
        now = timezone.now()
        return (
            self.status == 'ACTIVE' and
            self.actual_start <= now <= self.actual_end
        )


class SessionAttendance(models.Model):
    session = models.ForeignKey(
        Session,
        on_delete=models.CASCADE,
        related_name='attendances'
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='session_attendances'
    )

    # Calculated fields
    total_focus_time = models.IntegerField(default=0)  # seconds
    total_session_time = models.IntegerField(default=0)  # seconds
    focus_percentage = models.FloatField(default=0.0)
    is_present = models.BooleanField(default=False)  # >= 80% focus
    violation_count = models.IntegerField(default=0)

    # Timestamps
    joined_at = models.DateTimeField(auto_now_add=True)
    active_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('session', 'student')
        ordering = ['-joined_at']
        indexes = [
            models.Index(fields=['session', 'is_present']),
        ]

    def __str__(self):
        return f"{self.student.email} in {self.session.title}"

    def calculate_attendance(self):
        """Calculate attendance based on focus percentage"""
        threshold = self.session.focus_threshold
        self.is_present = self.focus_percentage >= threshold
        self.save(update_fields=['is_present'])
        return self.is_present


class FocusEvent(models.Model):
    EVENT_TYPE_CHOICES = (
        ('FOCUS_LOST', 'Focus Lost'),
        ('FOCUS_REGAINED', 'Focus Regained'),
        ('VIOLATION', 'Violation'),
        ('TAB_SWITCH', 'Tab Switch'),
        ('WINDOW_SWITCH', 'Window Switch'),
    )

    attendance = models.ForeignKey(
        SessionAttendance,
        on_delete=models.CASCADE,
        related_name='focus_events'
    )
    event_type = models.CharField(max_length=20, choices=EVENT_TYPE_CHOICES)

    # Context
    focus_before = models.IntegerField(default=100)  # %
    focus_after = models.IntegerField(default=100)  # %
    duration_unfocused = models.IntegerField(default=0)  # seconds

    # Details
    details = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['attendance', 'created_at']),
        ]

    def __str__(self):
        return f"{self.event_type} - {self.attendance.student.email}"
