from django.apps import AppConfig


class ArtworksConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'artworks'
    
    def ready(self):
        """Register models with admin when app is ready"""
        try:
            from . import admin
        except Exception:
            pass