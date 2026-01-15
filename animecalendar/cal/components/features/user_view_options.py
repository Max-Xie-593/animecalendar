from django_components import component, register

@register("user_view_options")
class UserViewOptions(component.Component):
    template_name = "features/html_templates/user_view_options.html"

    def get_context_data(self, is_watching=False, is_plan_to_watch=False):
        return {
            "is_watching": is_watching,
            "is_plan_to_watch": is_plan_to_watch,
        }
