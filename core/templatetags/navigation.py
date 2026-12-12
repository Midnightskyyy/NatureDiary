from django import template
from django.urls import reverse
from core.navigation import ROOTS, label, link, onward, parents

register = template.Library()


@register.simple_tag(takes_context=True)
def follow(context, name, *args, **query):
    url = reverse(name, args=args, query=query)
    if name in ROOTS:
        return url
    request = context['request']
    if name == 'chat_view' and request.resolver_match.url_name == 'chat_view':
        # The sidebar changes the conversation, without nesting it in another chat.
        steps = parents(request)
        return link(request, url, steps[:1] if steps and steps[0][0] == reverse('chat_list') else [])
    return onward(request, url, label(context))


@register.inclusion_tag('core/breadcrumbs.html', takes_context=True)
def breadcrumbs(context):
    request = context['request']
    steps = parents(request)
    return {'current': label(context), 'crumbs': [
        (link(request, url, steps[:i]), title)
        for i, (url, title) in enumerate(steps)
    ]}


@register.simple_tag(takes_context=True)
def previous_page(context, fallback):
    request = context['request']
    steps = parents(request)
    return link(request, steps[-1][0], steps[:-1]) if steps else reverse(fallback)


@register.simple_tag(takes_context=True)
def reset_filters(context):
    request = context['request']
    return link(request, request.path, parents(request))
