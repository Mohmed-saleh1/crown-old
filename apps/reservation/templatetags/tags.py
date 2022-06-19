from django import template

register = template.Library()

@register.simple_tag
def image_url(thumbnail):
    try:
        if thumbnail:
            return getattr(thumbnail, 'url', '#')
        return '#'
    except:
        return '#'
