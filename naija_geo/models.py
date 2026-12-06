from django.db import models
from django.utils.text import slugify


class Zone(models.TextChoices):
    NORTH_CENTRAL = "North Central"
    NORTH_EAST = "North East"
    NORTH_WEST = "North West"
    SOUTH_EAST = "South East"
    SOUTH_SOUTH = "South South"
    SOUTH_WEST = "South West"


class State(models.Model):
    """One of Nigeria's 36 states or the Federal Capital Territory (INEC code 01-37)."""

    code = models.CharField(max_length=2, unique=True, help_text="INEC state code")
    name = models.CharField(max_length=64, unique=True)
    slug = models.SlugField(max_length=64, unique=True)
    capital = models.CharField(max_length=64, blank=True)
    zone = models.CharField(max_length=16, choices=Zone.choices, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class LGA(models.Model):
    """A Local Government Area (774 in total, or Area Council in the FCT)."""

    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name="lgas")
    code = models.CharField(max_length=3, help_text="INEC LGA code, unique within the state")
    name = models.CharField(max_length=96)
    slug = models.SlugField(max_length=96)
    latitude = models.DecimalField(max_digits=8, decimal_places=5, null=True, blank=True)
    longitude = models.DecimalField(max_digits=8, decimal_places=5, null=True, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "LGA"
        verbose_name_plural = "LGAs"
        constraints = [
            models.UniqueConstraint(fields=["state", "code"], name="naija_geo_unique_lga_code"),
        ]

    def __str__(self):
        return f"{self.name}, {self.state.name}"

    @property
    def inec_code(self):
        return f"{self.state.code}/{self.code}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Ward(models.Model):
    """An electoral/registration ward inside an LGA (8,809 in total)."""

    lga = models.ForeignKey(LGA, on_delete=models.CASCADE, related_name="wards")
    code = models.CharField(max_length=3, help_text="INEC ward code, unique within the LGA")
    name = models.CharField(max_length=128)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["lga", "code"], name="naija_geo_unique_ward_code"),
        ]

    def __str__(self):
        return f"{self.name}, {self.lga.name}"

    @property
    def inec_code(self):
        return f"{self.lga.state.code}/{self.lga.code}/{self.code}"


class NigerianAddress(models.Model):
    """Abstract base: add state, LGA and ward fields to your own model.

    Pair it with ``naija_geo.forms.ChainedLocationMixin`` for linked dropdowns
    and server-side validation that the LGA belongs to the state, and so on.
    """

    state = models.ForeignKey(State, on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    lga = models.ForeignKey(LGA, on_delete=models.PROTECT, null=True, blank=True, related_name="+", verbose_name="LGA")
    ward = models.ForeignKey(Ward, on_delete=models.PROTECT, null=True, blank=True, related_name="+")

    class Meta:
        abstract = True
