from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Violation(models.Model):
    VIOLATION_TYPES = (
        ('FOCUS_LOSS', 'Focus Loss'),
        ('TAB_SWITCH', 'Tab Switch'),
        ('WINDOW_SWITCH', 'Window Switch'),
        ('SCREEN_BLANK', 'Screen Blank'),
        ('COPY_ATTEMPT', 'Copy Attempt'),
        ('PASTE_ATTEMPT', 'Paste Attempt'),
        ('DEVTOOLS', 'DevTools Access'),
    )

    SEVERITY_CHOICES = (
        (1, 'Low'),
        (2, 'Medium'),
        (3, 'High'),
    )

    attendance = models.ForeignKey(
        'exam_sessions.SessionAttendance',
        on_delete=models.CASCADE,
        related_name='violations'
    )
    violation_type = models.CharField(max_length=20, choices=VIOLATION_TYPES)
    severity = models.IntegerField(choices=SEVERITY_CHOICES, default=1)

    description = models.TextField()
    evidence = models.JSONField(null=True, blank=True)
    camera_snapshot_url = models.URLField(null=True, blank=True)

    # Review status
    is_reviewed = models.BooleanField(default=False)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_violations'
    )
    review_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['attendance', 'violation_type']),
        ]

    def __str__(self):
        return f"{self.violation_type} - {self.attendance.student.email}"
