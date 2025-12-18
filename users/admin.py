"""
Admin configuration for Users app
Note: Django admin doesn't natively support MongoEngine models,
but we create the admin classes for structure
"""
from django.contrib import admin
from django.contrib.admin import ModelAdmin
from .models import User
from .models_notification import Notification


class UserAdmin(ModelAdmin):
    """Admin interface for User model"""
    list_display = ('username', 'email', 'display_name', 'age', 'is_active', 'is_staff', 'created_at')
    list_filter = ('is_active', 'is_staff', 'created_at')
    search_fields = ('username', 'email', 'display_name', 'first_name', 'last_name')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Authentication', {
            'fields': ('username', 'email')
        }),
        ('Profile Information', {
            'fields': ('display_name', 'first_name', 'last_name', 'age', 'bio', 'profile_photo')
        }),
        ('Social Links', {
            'fields': ('socials',),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active', 'is_staff')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class NotificationAdmin(ModelAdmin):
    """Admin interface for Notification model"""
    list_display = ('title', 'get_user', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('title', 'message')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
    
    def get_user(self, obj):
        """Display username instead of user object"""
        return obj.user.username if obj.user else '-'
    get_user.short_description = 'User'
    
    fieldsets = (
        ('Notification Details', {
            'fields': ('user', 'title', 'message', 'notification_type', 'related_id')
        }),
        ('Status', {
            'fields': ('is_read',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
