from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'
    
    def ready(self):
        """Register models with admin when app is ready"""
        try:
            from . import admin
        except Exception:
            pass