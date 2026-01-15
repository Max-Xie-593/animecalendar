from django_components import component, register

@register("img_tag")
class ImgTag(component.Component):
    template_name = "elements/html_templates/img_tag.html"

    def get_context_data(self, src="", alt="", css_class="", style=""):
        return {
            "src": src,
            "alt": alt,
            "css_class": css_class,
            "style": style,
        }
