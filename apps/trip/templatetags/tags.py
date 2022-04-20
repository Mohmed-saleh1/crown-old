from django import template
from django.conf import settings

register = template.Library()


@register.filter(name='return_item')
def return_item(l, i):
    try:
        return l[i]
    except:
        return None


@register.filter(name='activate_first_item')
def activate_first_item(l, i):
    try:
        if i == 1:
            return "active"
        else:
            return ""
    except:
        return ""


@register.filter(name='get_item')
def get_item(d, i):
    try:
        return d.get(i, "-")
    except:
        return None


ALLOWABLE_VALUES = ("CONSTANT_NAME_1", "CONSTANT_NAME_2",)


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
