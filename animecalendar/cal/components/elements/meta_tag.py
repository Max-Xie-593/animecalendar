from django_components import component, register

@register("meta_tag")
class MetaTag(component.Component):
    template_name = "elements/html_templates/meta_tag.html"

    def get_context_data(self, attrs=None):
        return {
            "attrs": attrs or {},
        }
