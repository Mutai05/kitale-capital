"""
core/templatetags/kc_tags.py

Custom template tags and filters for Kitale Capital.
"""

from django import template

register = template.Library()


@register.filter(name="split")
def split_filter(value, delimiter=","):
    """Split a string into a list by delimiter. {{ "a|b|c"|split:"|" }}"""
    if not value:
        return []
    return value.split(delimiter)


@register.filter(name="currency")
def currency_filter(value):
    """Format a number as KES currency. {{ 100000|currency }} → KES 100,000"""
    try:
        return f"KES {float(value):,.0f}"
    except (ValueError, TypeError):
        return value


@register.simple_tag
def active_class(request, url_name, css_class="active"):
    """Return css_class if the current URL name matches."""
    if request.resolver_match and request.resolver_match.url_name == url_name:
        return css_class
    return ""
