from django.contrib import admin
from .models import Question, AIResponse, PromptCache


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['question_text', 'student', 'session', 'status', 'created_at']
    search_fields = ['question_text', 'student__email', 'session__title']
    list_filter = ['status', 'question_type', 'session', 'created_at']
    readonly_fields = ['id', 'created_at']


@admin.register(AIResponse)
class AIResponseAdmin(admin.ModelAdmin):
    list_display = ['question', 'confidence_score', 'tokens_used', 'response_time_ms', 'is_helpful', 'created_at']
    search_fields = ['question__question_text', 'response_text']
    list_filter = ['is_helpful', 'openai_model', 'created_at']
    readonly_fields = ['id', 'created_at']


@admin.register(PromptCache)
class PromptCacheAdmin(admin.ModelAdmin):
    list_display = ['cache_key', 'session', 'expires_at', 'created_at']
    search_fields = ['cache_key', 'session__title']
    list_filter = ['expires_at', 'created_at']
    readonly_fields = ['id', 'created_at']
