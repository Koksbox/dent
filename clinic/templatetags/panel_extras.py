from django import template

register = template.Library()


@register.filter
def getattribute(obj, name):
    try:
        value = getattr(obj, name)
    except AttributeError:
        return ''
    if callable(value) and not isinstance(value, type):
        try:
            return value()
        except TypeError:
            return value
    return value


@register.filter
def yesno_ru(value):
    return 'Да' if value else 'Нет'
