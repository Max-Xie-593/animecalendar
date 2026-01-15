from django_components import component, register
import uuid

@register("show_description")
class ShowDescription(component.Component):
    template_name = "features/html_templates/show_description.html"

    class Media:
        js = ("cal/js/features/toggle_description.js",)

    def get_context_data(self, description, **kwargs):
        # Generate a unique ID if one isn't provided (though ideally we should keep it stable if possible, but UUID is fine for transient renders)
        unique_id = f"desc-{uuid.uuid4().hex[:8]}"
        return {
            "description": description,
            "unique_id": unique_id,
        }
