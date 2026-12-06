from django import forms
from django.core.exceptions import ValidationError

from .models import LGA, State, Ward
from .widgets import ChainedSelect


def _name(obj):
    return obj.name


class ChainedLocationMixin:
    """Link a form's state -> LGA -> ward fields.

    * Narrows each queryset to the chosen parent, so a tampered POST is rejected.
    * Swaps in ``ChainedSelect`` widgets that refresh in the browser without jQuery.
    * Works with ModelForms (e.g. models built on ``NigerianAddress``) and plain forms.

    Rename the fields with ``naija_geo_fields = {"state": "...", "lga": "...", "ward": "..."}``.
    A form may use just state + LGA; the ward field is optional.
    """

    naija_geo_fields = {"state": "state", "lga": "lga", "ward": "ward"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        names = {role: n for role, n in self.naija_geo_fields.items() if n in self.fields}
        state_name, lga_name, ward_name = names.get("state"), names.get("lga"), names.get("ward")

        # Option labels are the bare name, matching what the JSON endpoints return, so a
        # list rendered on the server reads the same as one reloaded by chained.js. It
        # also avoids a query per option from LGA/Ward __str__ looking up the parent.
        if state_name:
            field = self.fields[state_name]
            field.queryset = State.objects.all()
            field.label_from_instance = _name
        if lga_name:
            state_id = self._naija_value(state_name) if state_name else None
            field = self.fields[lga_name]
            field.queryset = LGA.objects.filter(state_id=state_id) if state_id else LGA.objects.none()
            field.label_from_instance = _name
            if state_name:
                self._naija_widget(lga_name, "naija_geo:lgas", "state", state_name)
        if ward_name:
            lga_id = self._naija_value(lga_name) if lga_name else None
            field = self.fields[ward_name]
            field.queryset = Ward.objects.filter(lga_id=lga_id) if lga_id else Ward.objects.none()
            field.label_from_instance = _name
            if lga_name:
                self._naija_widget(ward_name, "naija_geo:wards", "lga", lga_name)

    def _naija_widget(self, name, url_name, param, parent_name):
        field = self.fields[name]
        old = field.widget
        field.widget = ChainedSelect(
            url_name, param, parent_id=self[parent_name].auto_id or "",
            empty_label=getattr(field, "empty_label", None) or "---------", attrs=old.attrs,
        )
        field.widget.choices = field.choices

    def _naija_value(self, name):
        """The parent's selected pk: posted data first, then initial, then the instance."""
        if self.is_bound:
            value = self.data.get(self.add_prefix(name))
        else:
            value = self.initial.get(name)
            if value is None and getattr(self, "instance", None) is not None:
                value = getattr(self.instance, f"{name}_id", None)
        if hasattr(value, "pk"):
            value = value.pk
        value = str(value) if value not in (None, "") else ""
        return int(value) if value.isdigit() else None

    def clean(self):
        cleaned = super().clean()
        names = self.naija_geo_fields
        state, lga, ward = (cleaned.get(names.get(r)) for r in ("state", "lga", "ward"))
        if state and lga and lga.state_id != state.pk:
            self.add_error(names["lga"], ValidationError("This LGA is not in the selected state.", code="mismatch"))
        if lga and ward and ward.lga_id != lga.pk:
            self.add_error(names["ward"], ValidationError("This ward is not in the selected LGA.", code="mismatch"))
        return cleaned


class LocationForm(ChainedLocationMixin, forms.Form):
    """Ready-made state -> LGA -> ward form."""

    state = forms.ModelChoiceField(queryset=State.objects.all())
    lga = forms.ModelChoiceField(queryset=LGA.objects.none(), label="LGA")
    ward = forms.ModelChoiceField(queryset=Ward.objects.none(), required=False)
