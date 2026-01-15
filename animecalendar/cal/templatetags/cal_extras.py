from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """
    Template filter to retrieve a value from a dictionary using a key.
    Usage: {{ my_dict|get_item:my_key }}
    """
    return dictionary.get(key)

@register.filter
def year_range(start_year, end_year):
    """
    Template filter to generate a range of years in descending order.
    Usage: {% for y in 2026|year_range:2020 %}
    """
    return range(start_year, end_year - 1, -1)
