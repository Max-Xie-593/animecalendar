from django_components import component, register

@register("settings_modal")
class SettingsModal(component.Component):
    template_name = "layout/html_templates/settings_modal.html"

    class Media:
        js = ("cal/js/components/modal.js",)

    def get_context_data(self, modal_id="settingsModal", **kwargs):
        context = {
            "modal_id": modal_id,
        }
        context.update(kwargs)
        return context
