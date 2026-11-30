from django.contrib import admin

from .models import DailyMenu, Subscription, SubscriptionPlan


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "duration_months", "multiplier", "is_active")
    list_editable = ("multiplier", "is_active")
    ordering = ("name",)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "plan",
        "started_at",
        "expires_at",
        "persons_count",
        "price",
        "is_paid",
        "is_active_display",
    )
    list_filter = ("is_paid", "plan")
    search_fields = ("user__email", "user__username")
    readonly_fields = ("started_at",)

    fieldsets = (
        (None, {"fields": ("user", "plan", "price", "is_paid")}),
        ("Сроки", {"fields": ("started_at", "expires_at")}),
        (
            "Настройки подборки",
            {"fields": ("persons_count", "meal_types", "menu_type", "allergy_to")},
        ),
    )

    @admin.display(description="активна", boolean=True)
    def is_active_display(self, obj):
        return obj.is_active


@admin.register(DailyMenu)
class DailyMenuAdmin(admin.ModelAdmin):
    list_display = ("subscription", "date")
    list_filter = ("date",)
    search_fields = ("subscription__user__email",)
