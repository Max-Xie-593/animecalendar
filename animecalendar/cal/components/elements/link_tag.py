from django_components import component, register

@register("link_tag")
class LinkTag(component.Component):
    template_name = "elements/html_templates/link_tag.html"

    def get_context_data(self, attrs=None):
        return {
            "attrs": attrs or {},
        }
