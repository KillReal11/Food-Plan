from django.contrib import admin
from django.utils.html import format_html

from .models import Ingredient, Recipe, RecipeIngredient


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ("name", "calories")
    search_fields = ("name",)


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 1
    raw_id_fields = ("ingredient",)


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ("title", "meal_type", "menu_type", "image_preview")
    list_select_related = ("meal_type", "menu_type")
    list_filter = ("meal_type", "menu_type")
    search_fields = ("title", "description")
    readonly_fields = ("image_preview",)
    inlines = [RecipeIngredientInline]
    fieldsets = (
        (None, {"fields": ("title", "description", "instruction", "image", "image_preview")}),
        ("Классификация", {"fields": ("meal_type", "menu_type")}),
    )

    @admin.display(description="калорийность 1 порции")
    def calories_display(self, obj):
        return f"{obj.total_calories:.2f} ккал"

    @admin.display(description="изображение")
    def image_preview(self, obj):
        if obj.image:
            return format_html("<img src='{}' style='max-height: 200px;' />", obj.image.url)
        return "—"
