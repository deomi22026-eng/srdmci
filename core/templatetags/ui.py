from django import template

register = template.Library()


@register.filter
def attr(obj, name):
    """Foti atributu husi objetu: {{ obj|attr:"naran" }}."""
    return getattr(obj, name, "")

@register.filter
def get_item(mapping, key):
    try:
        return mapping.get(key)
    except AttributeError:
        return None
