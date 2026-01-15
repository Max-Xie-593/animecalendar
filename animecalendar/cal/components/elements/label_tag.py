from django_components import component, register

@register("label_tag")
class LabelTag(component.Component):
    template_name = "elements/html_templates/label_tag.html"

    def get_context_data(self, content=None, for_attr="", css_class="", style="", id="", attrs={}):
        return {
            "content": content,
            "for_attr": for_attr,
            "css_class": css_class,
            "style": style,
            "id": id,
            "attrs": attrs,
        }
