from django.db import models


class MealType(models.Model):
    name = models.CharField("название", max_length=100, unique=True)
    price = models.DecimalField(
        "цена за месяц в тарифе", max_digits=10, decimal_places=2, default=0
    )
    order = models.PositiveSmallIntegerField("порядок", default=0)

    class Meta:
        verbose_name = "приём пищи"
        verbose_name_plural = "приёмы пищи"
        ordering = ["order"]

    def __str__(self):
        return self.name


class MenuType(models.Model):
    name = models.CharField("название", max_length=100, unique=True)
    slug = models.SlugField("код", max_length=50, unique=True, null=True, blank=True)

    class Meta:
        verbose_name = "тип меню"
        verbose_name_plural = "типы меню"

    def __str__(self):
        return self.name


class Allergen(models.Model):
    name = models.CharField("название", max_length=100, unique=True)

    class Meta:
        verbose_name = "аллерген"
        verbose_name_plural = "аллергены"

    def __str__(self):
        return self.name
