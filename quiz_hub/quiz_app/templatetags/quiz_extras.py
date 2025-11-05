# quiz_app/templatetags/quiz_extras.py
from django import template

register = template.Library()

# Your existing get_item filter (if you have it)
@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)

# NEW filter: int_to_char
@register.filter(name='int_to_char')
def int_to_char(value):
    """Converts an integer (0-25) to its corresponding uppercase letter (A-Z)."""
    try:
        num = int(value)
        if 0 <= num <= 25:
            # 65 is the ASCII code for 'A'
            return chr(65 + num) 
    except (ValueError, TypeError):
        # Handle cases where input is not a valid number
        pass 
    return '' # Return empty string for invalid input or out of range