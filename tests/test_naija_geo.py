import pytest
from django.core.management import call_command
from django.utils.html import escape

from naija_geo.forms import ChainedLocationMixin, LocationForm
from naija_geo.loader import read_dataset
from naija_geo.models import LGA, State, Ward

pytestmark = pytest.mark.django_db

# Official INEC LGA counts per state.
EXPECTED_LGAS = {
    "Abia": 17, "Adamawa": 21, "Akwa Ibom": 31, "Anambra": 21, "Bauchi": 20, "Bayelsa": 8, "Benue": 23,
    "Borno": 27, "Cross River": 18, "Delta": 25, "Ebonyi": 13, "Edo": 18, "Ekiti": 16, "Enugu": 17,
    "Federal Capital Territory": 6, "Gombe": 11, "Imo": 27, "Jigawa": 27, "Kaduna": 23, "Kano": 44,
    "Katsina": 34, "Kebbi": 21, "Kogi": 21, "Kwara": 16, "Lagos": 20, "Nasarawa": 13, "Niger": 25,
    "Ogun": 20, "Ondo": 18, "Osun": 30, "Oyo": 33, "Plateau": 17, "Rivers": 23, "Sokoto": 23,
    "Taraba": 16, "Yobe": 17, "Zamfara": 14,
}


@pytest.fixture
def geo():
    call_command("load_naija_geo", verbosity=0)


def test_dataset_counts():
    data = read_dataset()
    assert (len(data["states"]), len(data["lgas"]), len(data["wards"])) == (37, 774, 8809)


def test_load_counts_and_idempotent(geo):
    call_command("load_naija_geo")  # second run must not duplicate anything
    assert State.objects.count() == 37
    assert LGA.objects.count() == 774
    assert Ward.objects.count() == 8809


def test_every_state_has_correct_lga_count(geo):
    actual = {s.name: s.lgas.count() for s in State.objects.all()}
    assert actual == EXPECTED_LGAS


def test_every_lga_has_wards_and_every_state_has_capital_and_zone(geo):
    assert not LGA.objects.filter(wards__isnull=True).exists()
    assert not State.objects.filter(capital="").exists()
    assert not State.objects.filter(zone="").exists()


def test_delta_lgas_have_clean_names(geo):
    names = list(LGA.objects.filter(state__name="Delta").values_list("name", flat=True))
    assert len(names) == 25
    assert {"Aniocha South", "Ika North East", "Oshimili North", "Warri South West", "Uvwie"} <= set(names)
    assert not any(" - " in n or n.isupper() for n in names)


def test_inec_codes(geo):
    ward = Ward.objects.select_related("lga__state").get(lga__state__name="Abia", lga__code="01", code="01")
    assert ward.name == "Eziama" and ward.inec_code == "01/01/01"


def test_json_endpoints(client, geo):
    delta = State.objects.get(name="Delta")
    lgas = client.get("/naija-geo/lgas/", {"state": delta.pk}).json()["results"]
    assert len(lgas) == 25
    warri = next(l for l in lgas if l["name"] == "Warri South")
    wards = client.get("/naija-geo/wards/", {"lga": warri["id"]}).json()["results"]
    assert len(wards) == Ward.objects.filter(lga_id=warri["id"]).count() > 0
    assert client.get("/naija-geo/lgas/", {"state": "x"}).json() == {"results": []}
    assert len(client.get("/naija-geo/states/").json()["results"]) == 37


def test_form_accepts_matching_chain(geo):
    lga = LGA.objects.get(state__name="Lagos", name="Ikeja")
    ward = lga.wards.first()
    form = LocationForm(data={"state": lga.state_id, "lga": lga.pk, "ward": ward.pk})
    assert form.is_valid(), form.errors


def test_form_rejects_lga_from_other_state(geo):
    lagos = State.objects.get(name="Lagos")
    kano_lga = LGA.objects.filter(state__name="Kano").first()
    form = LocationForm(data={"state": lagos.pk, "lga": kano_lga.pk})
    assert not form.is_valid()
    assert "lga" in form.errors


def test_form_rejects_ward_from_other_lga(geo):
    a, b = LGA.objects.filter(state__name="Delta")[:2]
    form = LocationForm(data={"state": a.state_id, "lga": a.pk, "ward": b.wards.first().pk})
    assert not form.is_valid()
    assert "ward" in form.errors


def test_unbound_form_widgets_are_chained(geo):
    html = str(LocationForm())
    assert 'data-naija-parent="id_state"' in html
    assert 'data-naija-parent="id_lga"' in html
    assert 'data-naija-url="/naija-geo/lgas/"' in html
    assert "naija_geo/chained.js" in str(LocationForm().media)


def test_server_rendered_options_match_json_labels(client, geo, django_assert_max_num_queries):
    lga = LGA.objects.get(state__name="Kano", name="Kano Municipal")
    form = LocationForm(data={"state": lga.state_id, "lga": lga.pk, "ward": ""})

    # A fixed handful of queries (the three lists plus resolving the bound values),
    # not one per option: Kano alone has 44 LGAs.
    with django_assert_max_num_queries(5):
        html = str(form["lga"]) + str(form["ward"]) + str(form["state"])

    api_lgas = client.get("/naija-geo/lgas/", {"state": lga.state_id}).json()["results"]
    api_wards = client.get("/naija-geo/wards/", {"lga": lga.pk}).json()["results"]
    for row in api_lgas + api_wards:
        assert f'value="{row["id"]}">{escape(row["name"])}</option>' in html.replace(" selected", "")
    assert "Kano Municipal, Kano" not in html


def test_modelform_with_abstract_address(geo):
    from django import forms

    from tests.models import Customer

    class CustomerForm(ChainedLocationMixin, forms.ModelForm):
        class Meta:
            model = Customer
            fields = ["name", "state", "lga", "ward"]

    lga = LGA.objects.get(state__name="Delta", name="Uvwie")
    form = CustomerForm(data={"name": "Ada", "state": lga.state_id, "lga": lga.pk, "ward": lga.wards.first().pk})
    assert form.is_valid(), form.errors
    customer = form.save()

    # Editing an existing record pre-filters the dropdowns from the instance.
    edit = CustomerForm(instance=customer)
    assert edit.fields["lga"].queryset.count() == 25
    assert edit.fields["ward"].queryset.count() == lga.wards.count()
