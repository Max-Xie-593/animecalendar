from django_components import component, register

@register("no_shows_message")
class NoShowsMessage(component.Component):
    template_name = "layout/html_templates/no_shows_message.html"

    def get_context_data(self, current_status=None, current_username=None, **kwargs):
        return {
            "current_status": current_status,
            "current_username": current_username,
        }
