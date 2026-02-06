from django.contrib import admin
from .models import SessionAnalytics, WebsiteUserActivity


@admin.register(SessionAnalytics)
class SessionAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['session', 'total_students_attended', 'attendance_percentage', 'average_focus_time', 'updated_at']
    search_fields = ['session__title']
    list_filter = ['updated_at']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(WebsiteUserActivity)
class WebsiteUserActivityAdmin(admin.ModelAdmin):
    list_display = ['date', 'role', 'login_count', 'session_count', 'average_violations']
    search_fields = ['role']
    list_filter = ['date', 'role']
    readonly_fields = ['id', 'created_at']
