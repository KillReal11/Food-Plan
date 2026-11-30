from django.contrib import admin

from .models import Allergen, MealType, MenuType


@admin.register(MealType)
class MealTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "order")
    list_editable = ("price", "order")
    ordering = ("order",)


@admin.register(MenuType)
class MenuTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)


@admin.register(Allergen)
class AllergenAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
