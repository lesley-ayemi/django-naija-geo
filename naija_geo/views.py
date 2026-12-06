"""Small JSON endpoints used by the chained dropdown widget (and usable by any frontend)."""

from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import LGA, State, Ward


def _options(qs):
    return JsonResponse({"results": [{"id": o.pk, "name": o.name} for o in qs]})


@require_GET
def states(request):
    return _options(State.objects.only("pk", "name"))


@require_GET
def lgas(request):
    state = request.GET.get("state", "")
    if not state.isdigit():
        return _options(LGA.objects.none())
    return _options(LGA.objects.filter(state_id=state).only("pk", "name"))


@require_GET
def wards(request):
    lga = request.GET.get("lga", "")
    if not lga.isdigit():
        return _options(Ward.objects.none())
    return _options(Ward.objects.filter(lga_id=lga).only("pk", "name"))
