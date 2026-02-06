from django.contrib import admin
from .models import StudentNote, NoteSyncLog


@admin.register(StudentNote)
class StudentNoteAdmin(admin.ModelAdmin):
    list_display = ['title', 'student', 'session', 'slide_number', 'is_synced', 'created_at']
    search_fields = ['title', 'content', 'student__email', 'session__title']
    list_filter = ['is_synced', 'session', 'created_at']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(NoteSyncLog)
class NoteSyncLogAdmin(admin.ModelAdmin):
    list_display = ['note', 'status', 'device', 'synced_at']
    search_fields = ['note__title', 'device']
    list_filter = ['status', 'device', 'synced_at']
    readonly_fields = ['id', 'synced_at']
