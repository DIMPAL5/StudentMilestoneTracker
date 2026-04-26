# Tracker app configuration
from django.apps import AppConfig


class TrackerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tracker'
    verbose_name = 'Project Tracker'

    def ready(self):
        """Import signals when app is ready"""
        import tracker.signals  # noqa