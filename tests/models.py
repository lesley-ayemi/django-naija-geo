from django.db import models

from naija_geo.models import NigerianAddress


class Customer(NigerianAddress):
    name = models.CharField(max_length=50)
