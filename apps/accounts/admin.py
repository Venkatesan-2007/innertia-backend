from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, College, UserProfile


@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'established_year', 'created_at']
    search_fields = ['name', 'code']
    list_filter = ['established_year', 'created_at']


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'first_name', 'last_name', 'role', 'college', 'is_active']
    search_fields = ['email', 'first_name', 'last_name', 'enrollment_number']
    list_filter = ['role', 'college', 'is_active', 'created_at']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Role & College', {
            'fields': ('role', 'college', 'department', 'enrollment_number', 'phone_number')
        }),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'login_count', 'is_blocked', 'created_at']
    search_fields = ['user__email', 'user__first_name']
    list_filter = ['is_blocked', 'created_at']
