from django_components import component, register

@register("div_tag")
class DivTag(component.Component):
    template_name = "elements/html_templates/div_tag.html"

    def get_context_data(self, content=None, css_class="", style="", id=""):
        return {
            "content": content,
            "css_class": css_class,
            "style": style,
            "id": id,
        }
