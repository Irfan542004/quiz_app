from django import template

register = template.Library()

@register.filter
def absolute(value):
    """Returns the absolute value of the argument."""
    try:
        return abs(value)
    except (TypeError, ValueError):
        return value