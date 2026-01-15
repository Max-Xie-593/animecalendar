from django_components import component, register

@register("head_tag")
class HeadTag(component.Component):
    template_name = "elements/html_templates/head_tag.html"

    def get_context_data(self, content=None):
        return {
            "content": content,
        }
