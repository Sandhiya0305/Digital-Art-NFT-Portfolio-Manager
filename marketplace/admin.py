"""
Admin configuration for Marketplace app
"""
from django.contrib import admin
from django.contrib.admin import ModelAdmin
from .models import Listing, Transaction, Sale


class ListingAdmin(ModelAdmin):
    """Admin interface for Listing model"""
    list_display = ('get_artwork', 'get_seller', 'starting_bid', 'current_bid', 'is_active', 'is_sold', 'created_at')
    list_filter = ('is_active', 'is_sold', 'created_at')
    search_fields = ('artwork__title',)
    readonly_fields = ('created_at', 'updated_at', 'sold_at')
    ordering = ('-created_at',)
    
    def get_artwork(self, obj):
        """Display artwork title"""
        return obj.artwork.title if obj.artwork else '-'
    get_artwork.short_description = 'Artwork'
    
    def get_seller(self, obj):
        """Display seller username"""
        return obj.seller.username if obj.seller else '-'
    get_seller.short_description = 'Seller'
    
    fieldsets = (
        ('Listing Details', {
            'fields': ('artwork', 'seller', 'starting_bid', 'current_bid', 'highest_bidder')
        }),
        ('Status', {
            'fields': ('is_active', 'is_sold')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'sold_at'),
            'classes': ('collapse',)
        }),
    )


class TransactionAdmin(ModelAdmin):
    """Admin interface for Transaction model"""
    list_display = ('get_artwork', 'get_seller', 'get_buyer', 'amount', 'transaction_date')
    list_filter = ('transaction_date',)
    search_fields = ('artwork__title',)
    readonly_fields = ('transaction_date',)
    ordering = ('-transaction_date',)
    
    def get_artwork(self, obj):
        """Display artwork title"""
        return obj.artwork.title if obj.artwork else '-'
    get_artwork.short_description = 'Artwork'
    
    def get_seller(self, obj):
        """Display seller username"""
        return obj.seller.username if obj.seller else '-'
    get_seller.short_description = 'Seller'
    
    def get_buyer(self, obj):
        """Display buyer username"""
        return obj.buyer.username if obj.buyer else '-'
    get_buyer.short_description = 'Buyer'
    
    fieldsets = (
        ('Transaction Details', {
            'fields': ('listing', 'artwork', 'seller', 'buyer', 'amount')
        }),
        ('Timestamps', {
            'fields': ('transaction_date',),
            'classes': ('collapse',)
        }),
    )


class SaleAdmin(ModelAdmin):
    """Admin interface for Sale model"""
    list_display = ('get_artwork', 'get_seller', 'get_buyer', 'amount', 'timestamp')
    list_filter = ('timestamp',)
    search_fields = ('artwork__title',)
    readonly_fields = ('timestamp',)
    ordering = ('-timestamp',)
    
    def get_artwork(self, obj):
        """Display artwork title"""
        return obj.artwork.title if obj.artwork else '-'
    get_artwork.short_description = 'Artwork'
    
    def get_seller(self, obj):
        """Display seller username"""
        return obj.seller.username if obj.seller else '-'
    get_seller.short_description = 'Seller'
    
    def get_buyer(self, obj):
        """Display buyer username"""
        return obj.buyer.username if obj.buyer else '-'
    get_buyer.short_description = 'Buyer'
    
    fieldsets = (
        ('Sale Details', {
            'fields': ('artwork', 'seller', 'buyer', 'amount', 'bid_id')
        }),
        ('Timestamps', {
            'fields': ('timestamp',),
            'classes': ('collapse',)
        }),
    )


try:
    admin.site.register(Listing, ListingAdmin)
except (TypeError, AttributeError, ValueError):
    pass

try:
    admin.site.register(Transaction, TransactionAdmin)
except (TypeError, AttributeError, ValueError):
    pass

try:
    admin.site.register(Sale, SaleAdmin)
except (TypeError, AttributeError, ValueError):
    pass
