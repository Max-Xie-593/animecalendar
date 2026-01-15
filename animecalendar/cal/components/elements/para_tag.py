from django_components import component, register

@register("para_tag")
class ParaTag(component.Component):
    template_name = "elements/html_templates/para_tag.html"

    def get_context_data(self, content=None, css_class="", style=""):
        return {
            "content": content,
            "css_class": css_class,
            "style": style,
        }
