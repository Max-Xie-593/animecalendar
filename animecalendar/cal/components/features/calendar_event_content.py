from django_components import component

@component.register("calendar_event_content")
class CalendarEventContent(component.Component):
    template_name = "cal/components/features/html_templates/calendar_event_content.html"

    def get_context_data(self, show, **kwargs):
        return {
            "show": show,
        }
