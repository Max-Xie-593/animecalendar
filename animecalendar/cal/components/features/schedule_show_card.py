from django_components import component, register

@register("schedule_show_card")
class ScheduleShowCard(component.Component):
    template_name = "features/html_templates/schedule_show_card.html"

    def get_context_data(self, show=None):
        return {
            "show": show,
        }
