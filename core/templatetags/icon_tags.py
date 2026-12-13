from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.simple_tag
def icon(name, class_name="nd-icon"):
    """
    Выводит иконку из спрайта.
    Использование: {% icon 'search' %} или {% icon 'search' 'nd-icon-lg' %}
    """
    return mark_safe(
        f'<svg class="{class_name}" aria-hidden="true">'
        f'<use href="/static/icons/icons.svg#{name}"></use>'
        f'</svg>'
    )