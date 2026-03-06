#  Хронит функсии для возврашение на любую страницу
from Avto_uz.models import Category
from django import template

register = template.Library()


# Функсия для возрошение всех категории
@register.simple_tag()
def get_categories():
    categories = Category.objects.all()
    return categories
