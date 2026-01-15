from django_components import component, register

@register("main_tag")
class MainTag(component.Component):
    template_name = "elements/html_templates/main_tag.html"

    def get_context_data(self, content=None, css_class="", id="", style=""):
        return {
            "content": content,
            "css_class": css_class,
            "id": id,
            "style": style,
        }
