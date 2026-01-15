from django_components import component, register

@register("h2_tag")
class H2Tag(component.Component):
    template_name = "elements/html_templates/h2_tag.html"

    def get_context_data(self, content=None, css_class="", style=""):
        return {
            "content": content,
            "css_class": css_class,
            "style": style,
        }
