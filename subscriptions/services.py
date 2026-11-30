import calendar
import random
import uuid

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from yookassa import Configuration, Payment

from recipes.models import Recipe

from .models import DailyMenu, Subscription


def add_months(value, months):
    """Прибавляет месяцы к дате; 31 января + 1 месяц = 28 (29) февраля."""
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return value.replace(year=year, month=month, day=day)


@transaction.atomic
def create_subscription(user, *, plan, menu_type, meal_types, persons_count, allergens):
    subscription = Subscription.objects.create(
        user=user,
        plan=plan,
        menu_type=menu_type,
        persons_count=persons_count,
        expires_at=add_months(timezone.now(), plan.duration_months),
        price=Subscription.calculate_price(meal_types, plan),
        is_paid=False,
    )
    subscription.meal_types.set(meal_types)
    subscription.allergy_to.set(allergens)
    return subscription


def get_or_create_daily_menu(subscription, date):
    menu, created = DailyMenu.objects.get_or_create(
        subscription=subscription,
        date=date,
    )

    if created:
        _choose_recipes(menu, subscription)

    return DailyMenu.objects.for_subscription(subscription, date).with_recipes().first()


def _choose_recipes(daily_menu, subscription):
    meal_types = list(subscription.meal_types.order_by("order"))
    excluded = list(subscription.allergy_to.values_list("id", flat=True))

    chosen = []

    for meal in meal_types:
        suitable_recipes = list(
            Recipe.objects.filter(meal_type=meal, menu_type=subscription.menu_type)
            .exclude(recipe_ingredients__ingredient__allergens__id__in=excluded)
            .distinct()
        )
        if suitable_recipes:
            chosen.append(random.choice(suitable_recipes))

    daily_menu.recipes.set(chosen)


def _configure_yookassa():
    Configuration.account_id = settings.YOOKASSA_SHOP_ID
    Configuration.secret_key = settings.YOOKASSA_SECRET_KEY


def create_payment(subscription, return_url):
    _configure_yookassa()
    payment = Payment.create(
        {
            "amount": {"value": str(subscription.price), "currency": "RUB"},
            "confirmation": {"type": "redirect", "return_url": return_url},
            "capture": True,
            "description": f"Подписка FoodPlan №{subscription.pk}",
            "metadata": {"subscription_id": subscription.pk},
        },
        str(uuid.uuid4()),
    )
    subscription.payment_id = payment.id
    subscription.save(update_fields=["payment_id"])
    return payment.confirmation.confirmation_url


def sync_payment_status(subscription):
    if subscription.is_paid:
        return "succeeded"
    if not subscription.payment_id:
        return None
    _configure_yookassa()
    status = Payment.find_one(subscription.payment_id).status
    if status == "succeeded":
        subscription.is_paid = True
        subscription.save(update_fields=["is_paid"])
    return status
