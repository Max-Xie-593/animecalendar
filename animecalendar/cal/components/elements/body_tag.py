from django_components import component, register

@register("body_tag")
class BodyTag(component.Component):
    template_name = "elements/html_templates/body_tag.html"

    def get_context_data(self, content=None, css_class="", id="", style=""):
        return {
            "content": content,
            "css_class": css_class,
            "id": id,
            "style": style,
        }
