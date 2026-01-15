from django.apps import AppConfig


class CalConfig(AppConfig):
    """
    Configuration class for the 'cal' (AnimeCalendar) application.
    Handles startup initialization like loading strings and registering components.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cal'

    def ready(self):
        from .services import StringService
        StringService.initialize()

        import cal.components.elements
        import cal.components.layout
        import cal.components.features