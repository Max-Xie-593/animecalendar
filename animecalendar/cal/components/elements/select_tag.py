from django_components import component, register

@register("select_tag")
class SelectTag(component.Component):
    template_name = "elements/html_templates/select_tag.html"

    def get_context_data(self, name="", css_class="", style="", id="", attrs={}):
        return {
            "name": name,
            "css_class": css_class,
            "style": style,
            "id": id,
            "attrs": attrs,
        }
