from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from recipes import views as recipes_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", recipes_views.home, name="home"),
    path("", include("users.urls")),
    path("", include("subscriptions.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
