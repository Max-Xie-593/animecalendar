from django import template
from ..services import StringService

register = template.Library()

from django.utils.safestring import mark_safe

@register.simple_tag
def get_string(string_id):
    """
    Retrieves a localized string from the StringService and marks it as safe for HTML.
    Usage: {% get_string "my_string_id" %}
    """
    return mark_safe(StringService.get_string(string_id))

@register.simple_tag
def get_day_name(day_name):
    """
    Retrieves a localized day name (e.g., translating "Monday").
    Usage: {% get_day_name "Monday" %}
    """
    return StringService.get_string(f"day_{day_name.lower()}")
