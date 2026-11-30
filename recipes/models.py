from decimal import Decimal

from django.db import models

from dictionaries.models import Allergen, MealType, MenuType


class Ingredient(models.Model):
    name = models.CharField("название", max_length=200, unique=True)
    calories = models.DecimalField(
        "калорийность на 100г", max_digits=7, decimal_places=2, default=0
    )
    allergens = models.ManyToManyField(
        Allergen, verbose_name="аллергены", blank=True, related_name="ingredients"
    )

    class Meta:
        verbose_name = "ингредиент"
        verbose_name_plural = "ингредиенты"

    def __str__(self):
        return self.name


class Recipe(models.Model):
    title = models.CharField("название", max_length=200)
    description = models.CharField("мини-описание", max_length=250, blank=True)
    instruction = models.TextField("инструкция приготовления")

    image = models.ImageField("изображение", upload_to="recipes/")

    meal_type = models.ForeignKey(
        MealType, verbose_name="приём пищи", on_delete=models.PROTECT, related_name="recipes"
    )
    menu_type = models.ForeignKey(
        MenuType, verbose_name="тип меню", on_delete=models.PROTECT, related_name="recipes"
    )
    ingredients = models.ManyToManyField(
        Ingredient, verbose_name="ингредиенты", through="RecipeIngredient", related_name="recipes"
    )

    created_at = models.DateTimeField("создан", auto_now_add=True)

    class Meta:
        verbose_name = "рецепт"
        verbose_name_plural = "рецепты"

    def __str__(self):
        return self.title

    @property
    def total_calories(self):
        return sum((ri.get_calories() for ri in self.recipe_ingredients.all()), Decimal("0"))

    def ingredients_for_persons(self, persons_count):
        return [
            {
                "name": ri.ingredient.name,
                "quantity": ri.quantity * persons_count,
                "calories": ri.get_calories(),
            }
            for ri in self.recipe_ingredients.all()
        ]


class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(
        Recipe, verbose_name="рецепт", on_delete=models.CASCADE, related_name="recipe_ingredients"
    )
    ingredient = models.ForeignKey(
        Ingredient,
        verbose_name="ингредиент",
        on_delete=models.PROTECT,
        related_name="ingredient_recipes",
    )
    quantity = models.DecimalField("количество (граммы)", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "ингредиент рецепта"
        verbose_name_plural = "ингредиенты рецепта"
        unique_together = ("recipe", "ingredient")

    def __str__(self):
        return f"{self.ingredient} — {self.quantity} г"

    def get_calories(self):
        return self.quantity * self.ingredient.calories / 100
