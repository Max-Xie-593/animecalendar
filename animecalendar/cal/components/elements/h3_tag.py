from django_components import component, register

@register("h3_tag")
class H3Tag(component.Component):
    template_name = "elements/html_templates/h3_tag.html"

    def get_context_data(self, content=None, css_class="", style=""):
        return {
            "content": content,
            "css_class": css_class,
            "style": style,
        }
