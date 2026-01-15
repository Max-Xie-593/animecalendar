from django_components import component

@component.register("calendar_event")
class CalendarEvent(component.Component):
    template_name = "cal/components/layout/html_templates/calendar_event.html"

    def get_context_data(self, show, is_horizontal=False, **kwargs):
        return {
            "show": show,
            "is_horizontal": is_horizontal,
        }
