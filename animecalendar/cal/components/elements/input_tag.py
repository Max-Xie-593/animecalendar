from django_components import component, register

@register("input_tag")
class InputTag(component.Component):
    template_name = "elements/html_templates/input_tag.html"

    def get_context_data(self, type="text", name="", value="", placeholder="", css_class="", style="", id="", attrs={}):
        return {
            "type": type,
            "name": name,
            "value": value,
            "placeholder": placeholder,
            "css_class": css_class,
            "style": style,
            "id": id,
            "attrs": attrs,
        }
