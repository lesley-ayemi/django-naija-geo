from django.urls import path

from . import views

app_name = "naija_geo"

urlpatterns = [
    path("states/", views.states, name="states"),
    path("lgas/", views.lgas, name="lgas"),
    path("wards/", views.wards, name="wards"),
]
