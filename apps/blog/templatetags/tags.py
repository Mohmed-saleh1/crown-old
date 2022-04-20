from django import template
from django.conf import settings

register = template.Library()


@register.simple_tag
def value_from_settings(name):
    return getattr(settings, name, '')


@register.simple_tag
def image_url(thumbnail):
    try:
        if thumbnail:
            return getattr(thumbnail, 'url', '#')
        return '#'
    except:
        return '#'
