from django_components import component, register

@register("header_nav")
class HeaderNav(component.Component):
    template_name = "layout/html_templates/header_nav.html"

    def get_context_data(self, 
                       schedule_title=None, 
                       user_is_authenticated=False, 
                       current_username=None, 
                       is_seasonal=False,
                       current_view_name="weekly_schedule",
                       **kwargs):
        return {
            "schedule_title": schedule_title,
            "user_is_authenticated": user_is_authenticated,
            "current_username": current_username,
            "is_seasonal": is_seasonal,
            "current_view_name": current_view_name,
        }
