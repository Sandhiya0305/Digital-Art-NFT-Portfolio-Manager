"""
Admin configuration for Artworks app
"""
from django.contrib import admin
from django.contrib.admin import ModelAdmin
from .models import Artwork


class ArtworkAdmin(ModelAdmin):
    """Admin interface for Artwork model"""
    list_display = ('title', 'get_creator', 'get_owner', 'is_published', 'status', 'views', 'created_at')
    list_filter = ('is_published', 'status', 'created_at')
    search_fields = ('title', 'description')
    readonly_fields = ('artwork_id', 'created_at', 'updated_at', 'views')
    ordering = ('-created_at',)
    
    def get_creator(self, obj):
        """Display creator username"""
        return obj.creator.username if obj.creator else '-'
    get_creator.short_description = 'Creator'
    
    def get_owner(self, obj):
        """Display owner username"""
        return obj.owner.username if obj.owner else '-'
    get_owner.short_description = 'Owner'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'artwork_id')
        }),
        ('Ownership', {
            'fields': ('creator', 'owner')
        }),
        ('Publishing', {
            'fields': ('is_published', 'published_at')
        }),
        ('Marketplace', {
            'fields': ('status', 'current_bid', 'reserve_price', 'auction_end_date'),
            'classes': ('collapse',)
        }),
        ('Statistics', {
            'fields': ('views',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


try:
    admin.site.register(Artwork, ArtworkAdmin)
except (TypeError, AttributeError, ValueError):
    pass
