from django.shortcuts import render

from .models import Recipe


def home(request):
    recipes = Recipe.objects.select_related("meal_type").order_by("?")[:5]
    return render(request, "index.html", {"recipes": recipes})
