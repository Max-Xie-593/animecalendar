from django_components import component, register

@register("form_tag")
class FormTag(component.Component):
    template_name = "elements/html_templates/form_tag.html"

    def get_context_data(self, action="", method="post", css_class="", style="", id="", attrs={}):
        return {
            "action": action,
            "method": method,
            "css_class": css_class,
            "style": style,
            "id": id,
            "attrs": attrs,
        }
