from django.db import models

from naija_geo.models import NigerianAddress


class Address(NigerianAddress):
    """Adds state, lga and ward foreign keys from the abstract base."""

    full_name = models.CharField(max_length=100)
    street = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.full_name}, {self.lga or ''}"
