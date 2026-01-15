from django_components import component, register

@register("option_tag")
class OptionTag(component.Component):
    template_name = "elements/html_templates/option_tag.html"

    def get_context_data(self, value="", selected=False, css_class="", style="", id="", attrs={}):
        return {
            "value": value,
            "selected": selected,
            "css_class": css_class,
            "style": style,
            "id": id,
            "attrs": attrs,
        }
