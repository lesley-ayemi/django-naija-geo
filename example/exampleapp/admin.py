from django.contrib import admin

from .forms import AddressForm
from .models import Address


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    form = AddressForm  # chained dropdowns in the admin too
    list_display = ("full_name", "state", "lga", "ward")
