from django import template
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def icon(name, class_name="nd-icon"):
    return format_html(
        '<svg class="{}" aria-hidden="true"><use href="#{}"></use></svg>',
        class_name, name,
    )
