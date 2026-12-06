from django.contrib import admin
from django.urls import include, path

from exampleapp import views

urlpatterns = [
    path("", views.address, name="address"),
    path("admin/", admin.site.urls),
    path("naija-geo/", include("naija_geo.urls")),
]
