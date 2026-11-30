import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from dictionaries.constants import DEFAULT_MENU_IMAGE, MENU_IMAGES
from subscriptions.forms import MAX_PERSONS, OrderForm

from .models import Subscription
from .services import (
    create_payment,
    create_subscription,
    get_or_create_daily_menu,
    sync_payment_status,
)

logger = logging.getLogger(__name__)


def _order_context(request, form):
    menu_types = [
        {"obj": menu, "image": MENU_IMAGES.get(menu.slug, DEFAULT_MENU_IMAGE), "number": number}
        for number, menu in enumerate(form.fields["menu_type"].queryset, start=1)
    ]
    plans = list(form.fields["plan"].queryset)
    allergens = list(form.fields["allergies"].queryset)

    if form.is_bound:
        # Показываем то, что человек уже выбрал (например, после ошибки)
        selected_menu = form.data.get("menu_type", "")
        selected_plan = form.data.get("plan", "")
        selected_persons = form.data.get("persons_count", "1")
        selected_allergies = form.data.getlist("allergies")
        meal_rows = [
            {"meal": meal, "checked": form.data.get(f"meal_{meal.pk}") == "1"}
            for meal in form.meals
        ]
    else:
        # ?menu=veg на ссылке заранее выбирает тарелку
        selected_menu = request.GET.get("menu", "")
        selected_plan = str(plans[0].pk) if plans else ""
        selected_persons = "1"
        selected_allergies = []
        meal_rows = [{"meal": meal, "checked": True} for meal in form.meals]

    # Данные для подсчёта стоимости на странице (итоговая цена считается на сервере)
    pricing = {
        "plans": {
            str(plan.pk): {"months": plan.duration_months, "multiplier": str(plan.multiplier)}
            for plan in plans
        },
        "meals": {str(meal.pk): str(meal.price) for meal in form.meals},
    }

    return {
        "form": form,
        "menu_types": menu_types,
        "plans": plans,
        "meal_rows": meal_rows,
        "persons_range": range(1, MAX_PERSONS + 1),
        "allergens": allergens,
        "selected_menu": selected_menu,
        "selected_plan": selected_plan,
        "selected_persons": selected_persons,
        "selected_allergies": selected_allergies,
        "pricing": pricing,
    }


def order(request):
    if (
        request.user.is_authenticated
        and Subscription.objects.for_user(request.user).active().exists()
    ):
        return redirect("users:lk")
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect_to_login(request.path)

        form = OrderForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            subscription = create_subscription(
                request.user,
                plan=data["plan"],
                menu_type=data["menu_type"],
                meal_types=form.selected_meals,
                persons_count=data["persons_count"],
                allergens=data["allergies"],
            )
            return_url = request.build_absolute_uri(
                reverse("subscriptions:payment_return", args=[subscription.pk])
            )
            try:
                confirmation_url = create_payment(subscription, return_url)
            except Exception:
                logger.exception("Не удалось создать платёж для подписки %s", subscription.pk)
                subscription.delete()
                form.add_error(None, "Не удалось создать платёж. Попробуйте ещё раз позже.")
            else:
                return redirect(confirmation_url)
    else:
        form = OrderForm()

    return render(request, "order.html", _order_context(request, form))


def personal_account(request):
    return render(request, "lk.html")


def index(request):
    return render(request, "index.html")


@login_required
def today_menu(request):
    subscription = Subscription.objects.for_user(request.user).active().first()

    if not subscription:
        return render(request, "card3.html", {"subscription": None})

    today = timezone.now().date()
    daily_menu = get_or_create_daily_menu(subscription, today)

    persons_count = subscription.persons_count

    recipes_by_meal = {recipe.meal_type_id: recipe for recipe in daily_menu.recipes.all()}

    menu_items = []
    for meal_type in sorted(subscription.meal_types.all(), key=lambda meal_type: meal_type.order):
        recipe = recipes_by_meal.get(meal_type.id)
        if recipe:
            menu_items.append(
                {
                    "meal_type": meal_type,
                    "recipe": recipe,
                    "ingredients": recipe.ingredients_for_persons(persons_count),
                    "total_calories": recipe.total_calories,
                }
            )
        else:
            menu_items.append(
                {
                    "meal_type": meal_type,
                    "recipe": None,
                }
            )

    return render(
        request,
        "card3.html",
        {
            "subscription": subscription,
            "daily_menu": daily_menu,
            "menu_items": menu_items,
            "persons_count": persons_count,
        },
    )


@login_required
def payment_return_view(request, subscription_id):
    subscription = get_object_or_404(Subscription, pk=subscription_id, user=request.user)
    try:
        status = sync_payment_status(subscription)
    except Exception:
        logger.exception("Не удалось получить статус платежа %s", subscription.payment_id)
        status = None

    if status == "succeeded":
        messages.success(request, "Оплата прошла, подписка оформлена. Спасибо за заказ!")
    elif status == "canceled":
        messages.error(request, "Оплата не прошла. Оформите подписку ещё раз.")
    else:
        messages.info(request, "Платёж ещё обрабатывается. Обновите страницу чуть позже.")
    return redirect("users:lk")
