from django.contrib import admin
from .models import *

# Register your models here.
# Регистрация моделей
admin.site.register(Category)
# admin.site.register(Car)
admin.site.register(SystemCharacteristics)
admin.site.register(Comment)
# admin.site.register(Seller)
admin.site.register(ProfileUser)
admin.site.register(Ip)
admin.site.register(Favorite)


class CharacteristicsInline(admin.TabularInline):
    model = SystemCharacteristics
    fk_name = 'car'
    extra = 1


# Админ панель для автомобилей
@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'count_views', 'count_comment', 'seller', 'created_at')
    inlines = [CharacteristicsInline]
    list_display_links = ('id', 'title',)


# Админ панель для продавцов
class SellerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'phone', 'email', 'created_at')


admin.site.register(Seller, SellerAdmin)
