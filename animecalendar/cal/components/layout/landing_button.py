from django_components import component, register

@register("landing_button")
class LandingButton(component.Component):
    template_name = "cal/components/layout/html_templates/landing_button.html"

    def get_context_data(
        self,
        href,
        css_class,
        icon_class="",
        title_class="",
        description_class="",
        btn_class="",
        icon="",
        title="",
        description="",
        btn_text="",
    ):
        return {
            "href": href,
            "css_class": css_class,
            "icon_class": icon_class,
            "title_class": title_class,
            "description_class": description_class,
            "btn_class": btn_class,
            "icon": icon,
            "title": title,
            "description": description,
            "btn_text": btn_text,
        }
