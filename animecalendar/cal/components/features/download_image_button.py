from django_components import component, register

@register("download_image_button")
class DownloadImageButton(component.Component):
    template_name = "features/html_templates/download_image_button.html"

    class Media:
        js = ("cal/js/features/download_image.js",)

    def get_context_data(self, **kwargs):
        return {}
