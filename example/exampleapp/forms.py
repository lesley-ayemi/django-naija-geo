from django import forms

from naija_geo.forms import ChainedLocationMixin

from .models import Address


class AddressForm(ChainedLocationMixin, forms.ModelForm):
    class Meta:
        model = Address
        fields = ["full_name", "street", "state", "lga", "ward"]
