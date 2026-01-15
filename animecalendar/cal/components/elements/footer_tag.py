from django_components import component, register

@register("footer_tag")
class FooterTag(component.Component):
    template_name = "elements/html_templates/footer_tag.html"

    def get_context_data(self, content=None, css_class="", style=""):
        return {
            "content": content,
            "css_class": css_class,
            "style": style,
        }
