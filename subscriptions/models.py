from decimal import Decimal

from django.db import models
from django.utils import timezone

from dictionaries.models import Allergen, MealType, MenuType
from recipes.models import Recipe
from users.models import User


class SubscriptionPlan(models.Model):
    name = models.CharField("название", max_length=40, unique=True)
    duration_months = models.PositiveSmallIntegerField("длительность (месяцев)")
    multiplier = models.DecimalField(
        "множитель стоимости", max_digits=4, decimal_places=2, default=1.00
    )
    is_active = models.BooleanField("активен", default=True)

    class Meta:
        verbose_name = "тариф подписки"
        verbose_name_plural = "тарифы подписок"
        ordering = ["name"]

    def __str__(self):
        return self.name


class SubscriptionQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_paid=True, expires_at__gt=timezone.now())

    def for_user(self, user):
        return self.filter(user=user).order_by("-started_at")


class Subscription(models.Model):
    user = models.ForeignKey(
        User, verbose_name="пользователь", on_delete=models.CASCADE, related_name="subscriptions"
    )
    plan = models.ForeignKey(SubscriptionPlan, verbose_name="тариф", on_delete=models.PROTECT)

    started_at = models.DateTimeField("дата начала", auto_now_add=True)
    expires_at = models.DateTimeField("дата окончания")

    persons_count = models.PositiveSmallIntegerField("количество персон", default=1)
    meal_types = models.ManyToManyField(
        MealType, verbose_name="приёмы пищи", related_name="subscriptions"
    )
    menu_type = models.ForeignKey(
        MenuType, verbose_name="тип меню", on_delete=models.PROTECT, related_name="subscriptions"
    )
    allergy_to = models.ManyToManyField(
        Allergen, verbose_name="аллергия на", blank=True, related_name="subscriptions"
    )
    price = models.DecimalField(
        "цена на момент покупки", max_digits=10, decimal_places=2, default=0
    )
    is_paid = models.BooleanField("оплачено", default=False)
    payment_id = models.CharField("ID платежа ЮKassa", max_length=64, blank=True)

    objects = SubscriptionQuerySet.as_manager()

    class Meta:
        verbose_name = "подписка"
        verbose_name_plural = "подписки"

    def __str__(self):
        return f"{self.user} — {self.plan}"

    @property
    def is_active(self):
        return self.is_paid and self.expires_at > timezone.now()

    @staticmethod
    def calculate_price(meal_types, plan):
        monthly_base = sum((m.price for m in meal_types), Decimal("0"))
        return (monthly_base * plan.multiplier).quantize(Decimal("0.01"))


class DailyMenuQuerySet(models.QuerySet):
    def for_subscription(self, subscription, date):
        return self.filter(subscription=subscription, date=date)

    def with_recipes(self):
        return self.prefetch_related(
            "recipes__meal_type",
            "recipes__recipe_ingredients__ingredient",
        )


class DailyMenu(models.Model):
    subscription = models.ForeignKey(
        Subscription, verbose_name="подписка", on_delete=models.CASCADE, related_name="daily_menus"
    )
    date = models.DateField("дата")
    recipes = models.ManyToManyField(Recipe, verbose_name="рецепты", related_name="daily_menus")

    objects = DailyMenuQuerySet.as_manager()

    class Meta:
        verbose_name = "меню на день"
        verbose_name_plural = "меню на день"
        unique_together = ("subscription", "date")

    def __str__(self):
        return f"{self.subscription} — {self.date}"
