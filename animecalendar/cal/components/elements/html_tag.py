from django_components import component, register

@register("html_tag")
class HtmlTag(component.Component):
    template_name = "elements/html_templates/html_tag.html"

    def get_context_data(self, content=None, lang="en", attrs=None):
        return {
            "content": content,
            "lang": lang,
            "attrs": attrs or {},
        }
