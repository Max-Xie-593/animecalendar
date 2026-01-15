from django_components import component, register

@register("messages_display")
class MessagesDisplay(component.Component):
    template_name = "layout/html_templates/messages_display.html"

    def get_context_data(self, message_list=None, **kwargs):
        return {
            "message_list": message_list,
        }
