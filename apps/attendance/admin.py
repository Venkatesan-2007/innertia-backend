from django.contrib import admin
from .models import Violation


@admin.register(Violation)
class ViolationAdmin(admin.ModelAdmin):
    list_display = ['violation_type', 'attendance', 'severity', 'is_reviewed', 'created_at']
    search_fields = ['attendance__student__email', 'description']
    list_filter = ['violation_type', 'severity', 'is_reviewed', 'created_at']
    readonly_fields = ['id', 'created_at']
    fieldsets = (
        ('Violation Info', {'fields': ('id', 'attendance', 'violation_type', 'severity')}),
        ('Details', {'fields': ('description', 'evidence', 'camera_snapshot_url')}),
        ('Review', {'fields': ('is_reviewed', 'reviewed_by', 'review_notes')}),
        ('Timestamp', {'fields': ('created_at',)}),
    )
