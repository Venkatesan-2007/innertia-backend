from django.contrib import admin
from .models import Content, Slide


@admin.register(Content)
class ContentAdmin(admin.ModelAdmin):
    list_display = ['title', 'content_type', 'faculty', 'college', 'total_slides', 'is_parsed', 'uploaded_at']
    search_fields = ['title', 'faculty__email', 'college__name']
    list_filter = ['content_type', 'is_parsed', 'college', 'uploaded_at']
    readonly_fields = ['id', 'file_size', 'mime_type', 'uploaded_at', 'updated_at']
    fieldsets = (
        ('Basic Info', {'fields': ('id', 'title', 'description', 'content_type')}),
        ('Owner', {'fields': ('faculty', 'college')}),
        ('File Info', {'fields': ('file', 'file_size', 'mime_type')}),
        ('Processing', {'fields': ('is_parsed', 'total_slides', 'parse_error')}),
        ('Faculty Notes', {'fields': ('notes',)}),
        ('Timestamps', {'fields': ('uploaded_at', 'updated_at')}),
    )


@admin.register(Slide)
class SlideAdmin(admin.ModelAdmin):
    list_display = ['slide_number', 'content', 'title']
    search_fields = ['title', 'content__title', 'text_content']
    list_filter = ['content', 'created_at']
    readonly_fields = ['id', 'created_at']
