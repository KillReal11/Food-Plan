from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "users"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("registration/", views.registration, name="registration"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("lk/", views.lk_view, name="lk"),
]
