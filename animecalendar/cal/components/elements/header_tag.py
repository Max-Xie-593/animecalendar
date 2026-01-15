from django_components import component, register

@register("header_tag")
class HeaderTag(component.Component):
    template_name = "elements/html_templates/header_tag.html"

    def get_context_data(self, content=None, css_class="", style=""):
        return {
            "content": content,
            "css_class": css_class,
            "style": style,
        }
