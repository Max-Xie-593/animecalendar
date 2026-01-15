from django_components import component, register

@register("h1_tag")
class H1Tag(component.Component):
    template_name = "elements/html_templates/h1_tag.html"

    def get_context_data(self, content=None, css_class="", style=""):
        return {
            "content": content,
            "css_class": css_class,
            "style": style,
        }
