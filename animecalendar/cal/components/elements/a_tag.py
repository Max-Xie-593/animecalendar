from django_components import component, register

@register("a_tag")
class ATag(component.Component):
    template_name = "elements/html_templates/a_tag.html"

    def get_context_data(self, href="#", content=None, css_class="", target="_self", style=""):
        return {
            "href": href,
            "content": content,
            "css_class": css_class,
            "target": target,
            "style": style,
        }
