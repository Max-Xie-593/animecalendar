from django_components import component, register

@register("script_tag")
class ScriptTag(component.Component):
    template_name = "elements/html_templates/script_tag.html"

    def get_context_data(self, content=None, attrs=None):
        return {
            "content": content,
            "attrs": attrs or {},
        }
