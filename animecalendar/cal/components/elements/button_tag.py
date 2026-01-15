from django_components import component, register

@register("button_tag")
class ButtonTag(component.Component):
    template_name = "elements/html_templates/button_tag.html"

    def get_context_data(self, content=None, css_class="", type="button", style="", onclick=""):
        return {
            "content": content,
            "css_class": css_class,
            "type": type,
            "style": style,
            "onclick": onclick,
        }
