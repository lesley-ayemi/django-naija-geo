# django-naija-geo

[![Tests](https://github.com/lesley-ayemi/django-naija-geo/actions/workflows/tests.yml/badge.svg)](https://github.com/lesley-ayemi/django-naija-geo/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/django-naija-geo)](https://pypi.org/project/django-naija-geo/)

All of Nigeria's **37 states, 774 LGAs and 8,809 wards** for Django, using INEC's official codes, with chained dropdowns that need no jQuery.

General packages like `django-cities-light` only list cities above a population threshold and have no LGA level. That makes them a poor fit for Nigerian addresses: Delta, for example, has 25 LGAs but only about 14 "cities". This package uses the administrative levels Nigerians actually use.

| Level | Count | Source |
|---|---|---|
| States (incl. FCT) | 37 | INEC |
| LGAs / Area Councils | 774 | INEC |
| Wards | 8,809 | INEC |

Each state has its capital and geopolitical zone, and 725 of the 774 LGAs have coordinates.

## Install

```bash
pip install django-naija-geo
```

```python
# settings.py
INSTALLED_APPS = [..., "naija_geo"]

# urls.py
path("naija-geo/", include("naija_geo.urls")),
```

```bash
python manage.py migrate
python manage.py load_naija_geo          # safe to re-run; updates in place
python manage.py load_naija_geo --no-wards   # states and LGAs only
```

## Use it in a model

```python
from naija_geo.models import NigerianAddress

class Address(NigerianAddress):      # adds state, lga, ward foreign keys
    street = models.CharField(max_length=200)
```

Or add your own `ForeignKey`s to `naija_geo.State`, `LGA` and `Ward`.

## Chained form

```python
from naija_geo.forms import ChainedLocationMixin

class AddressForm(ChainedLocationMixin, forms.ModelForm):
    class Meta:
        model = Address
        fields = ["street", "state", "lga", "ward"]
```

```html
{{ form.media }}   {# loads naija_geo/chained.js #}
{{ form }}
```

What the mixin does:

- Choosing a state reloads the LGA list, and choosing an LGA reloads the wards.
- On the server it narrows each queryset to the chosen parent, so a tampered POST (for example, a Kano LGA under Lagos) fails validation.
- When editing an existing record, the dropdowns are pre-filtered from the instance.
- Ward is optional; leave it out of `fields` to stop at LGA.
- Different field names: `naija_geo_fields = {"state": "home_state", "lga": "home_lga"}`.
- The same form works in the Django admin (`form = AddressForm`), including inlines.
- There's a ready-made `naija_geo.forms.LocationForm` for non-model forms.

## JSON endpoints

| URL | Returns |
|---|---|
| `/naija-geo/states/` | `{"results": [{"id": 1, "name": "Abia"}, ...]}` |
| `/naija-geo/lgas/?state=<id>` | the LGAs in that state |
| `/naija-geo/wards/?lga=<id>` | the wards in that LGA |

Handy for React, Vue or mobile frontends.

## Model fields

- `State`: `code` (INEC 01–37), `name`, `slug`, `capital`, `zone`
- `LGA`: `state`, `code`, `name`, `slug`, `latitude`, `longitude`, `inec_code` → `"10/15"`
- `Ward`: `lga`, `code`, `name`, `inec_code` → `"10/15/03"`

## Example project

```bash
cd example
python manage.py migrate && python manage.py load_naija_geo && python manage.py runserver
```

## Development

```bash
pip install -e ".[test]" && pytest
```

The tests check every state's LGA count against INEC's published figures, that the import is idempotent, that names are clean, the endpoints, and form validation. They pass on Django 4.2, 5.2, 6.0 and 6.1.

To rebuild the dataset from source, run `tools/clean_data.py` (see `NOTICE`).

## Roadmap

- Polling units (176,846), as an optional extra
- Towns and villages mapped to LGAs
- More countries using the same State → LGA → Ward-style pattern

## Licence

MIT. Data attribution is in `NOTICE`.
