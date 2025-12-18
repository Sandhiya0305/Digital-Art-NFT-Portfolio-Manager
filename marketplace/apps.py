from django.apps import AppConfig


class MarketplaceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'marketplace'
    
    def ready(self):
        """Register models with admin when app is ready"""
        try:
            from . import admin
        except Exception:
            pass