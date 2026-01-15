from django_components import component

@component.register("calendar_tooltip")
class CalendarTooltip(component.Component):
    template_name = "cal/components/features/html_templates/calendar_tooltip.html"

    def get_context_data(self, show, **kwargs):
        return {
            "show": show,
        }
