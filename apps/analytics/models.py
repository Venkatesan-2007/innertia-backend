from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class SessionAnalytics(models.Model):
    """Pre-aggregated analytics for dashboards"""
    session = models.OneToOneField(
        'exam_sessions.Session',
        on_delete=models.CASCADE,
        related_name='analytics'
    )

    total_students_scheduled = models.IntegerField(default=0)
    total_students_attended = models.IntegerField(default=0)
    attendance_percentage = models.FloatField(default=0.0)

    average_focus_time = models.FloatField(default=0.0)
    average_violations = models.FloatField(default=0.0)
    average_violation_severity = models.FloatField(default=0.0)

    total_questions_asked = models.IntegerField(default=0)
    total_ai_responses = models.IntegerField(default=0)
    avg_response_time_ms = models.FloatField(default=0.0)

    total_notes_taken = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Analytics: {self.session.title}"


class WebsiteUserActivity(models.Model):
    """Anonymous analytics dashboard"""
    date = models.DateField()
    role = models.CharField(
        max_length=20,
        choices=[
            ('SUPER_ADMIN', 'Super Admin'),
            ('COLLEGE_ADMIN', 'College Admin'),
            ('FACULTY', 'Faculty'),
            ('STUDENT', 'Student'),
        ]
    )

    login_count = models.IntegerField(default=0)
    session_count = models.IntegerField(default=0)
    total_focus_time = models.IntegerField(default=0)  # seconds
    average_violations = models.FloatField(default=0.0)
    total_questions_asked = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('date', 'role')
        ordering = ['-date']

    def __str__(self):
        return f"{self.role} activity on {self.date}"
