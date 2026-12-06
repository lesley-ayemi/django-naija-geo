from django import forms
from django.urls import reverse


class ChainedSelect(forms.Select):
    """A <select> that reloads its options from a JSON endpoint when its parent changes.

    ``ChainedLocationMixin`` wires these up for you; use the widget directly only for
    custom layouts. ``parent_id`` is the HTML id of the parent <select>.
    """

    def __init__(self, url_name, param, parent_id="", empty_label="---------", attrs=None):
        super().__init__(attrs)
        self.url_name, self.param, self.parent_id, self.empty_label = url_name, param, parent_id, empty_label

    @property
    def media(self):
        return forms.Media(js=["naija_geo/chained.js"])

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"]["attrs"].update(
            {
                "data-naija-parent": self.parent_id,
                "data-naija-url": reverse(self.url_name),
                "data-naija-param": self.param,
                "data-naija-empty": self.empty_label,
            }
        )
        return context
