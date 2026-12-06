from django.shortcuts import redirect, render

from .forms import AddressForm
from .models import Address


def address(request):
    form = AddressForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("address")
    recent = Address.objects.select_related("state", "lga", "ward").order_by("-pk")[:5]
    return render(request, "exampleapp/address.html", {"form": form, "recent": recent})
