from django.contrib import admin
from .models import Session, SessionAttendance, FocusEvent


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ['title', 'session_type', 'status', 'faculty', 'college', 'scheduled_start', 'actual_start']
    search_fields = ['title', 'faculty__email', 'college__name']
    list_filter = ['session_type', 'status', 'college', 'scheduled_start']
    readonly_fields = ['id', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Info', {'fields': ('id', 'title', 'description', 'session_type', 'status')}),
        ('Faculty & College', {'fields': ('faculty', 'college')}),
        ('Content', {'fields': ('content',)}),
        ('Scheduling', {'fields': ('scheduled_start', 'scheduled_end', 'actual_start', 'actual_end')}),
        ('Settings', {'fields': ('enable_focus_detection', 'focus_threshold', 'violation_limit', 'allow_notes', 'allow_doubt_clearing')}),
        ('Recording', {'fields': ('is_recording',)}),
        ('Metadata', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(SessionAttendance)
class SessionAttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'session', 'focus_percentage', 'is_present', 'violation_count']
    search_fields = ['student__email', 'session__title']
    list_filter = ['is_present', 'session', 'joined_at']
    readonly_fields = ['id', 'joined_at', 'active_at']


@admin.register(FocusEvent)
class FocusEventAdmin(admin.ModelAdmin):
    list_display = ['attendance', 'event_type', 'focus_before', 'focus_after', 'duration_unfocused', 'created_at']
    search_fields = ['attendance__student__email']
    list_filter = ['event_type', 'created_at']
    readonly_fields = ['id', 'created_at']
