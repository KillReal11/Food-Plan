from django.urls import path

from . import views

app_name = "subscriptions"

urlpatterns = [
    path("today-menu/", views.today_menu, name="today_menu"),
    path("order/", views.order, name="order"),
    path("payment/return/<int:subscription_id>/", views.payment_return_view, name="payment_return"),
]
