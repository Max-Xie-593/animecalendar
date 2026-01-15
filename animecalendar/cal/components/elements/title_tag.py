from django_components import component, register

@register("title_tag")
class TitleTag(component.Component):
    template_name = "elements/html_templates/title_tag.html"

    def get_context_data(self, content=None):
        return {
            "content": content,
        }
