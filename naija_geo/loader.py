"""Load the bundled INEC dataset into the database. Safe to run repeatedly."""

import json
from importlib import resources

from django.db import transaction

from .models import LGA, State, Ward


def read_dataset():
    with resources.files("naija_geo").joinpath("data/nigeria.json").open(encoding="utf-8") as fh:
        return json.load(fh)


@transaction.atomic
def load(include_wards=True, stdout=None):
    data = read_dataset()
    say = stdout.write if stdout else (lambda *_: None)

    # States
    existing = {s.code: s for s in State.objects.all()}
    for row in data["states"]:
        state = existing.get(row["code"]) or State(code=row["code"])
        state.name, state.capital, state.zone = row["name"], row["capital"], row["zone"]
        state.slug = ""
        state.save()
        existing[row["code"]] = state
    states = existing
    say(f"States: {len(data['states'])}")

    # LGAs
    lgas = {(l.state.code, l.code): l for l in LGA.objects.select_related("state")}
    new, changed = [], []
    for row in data["lgas"]:
        key = (row["state"], row["code"])
        lga = lgas.get(key)
        fields = dict(name=row["name"], latitude=row["lat"], longitude=row["lng"])
        if lga is None:
            lga = LGA(state=states[row["state"]], code=row["code"], **fields)
            lga.slug = _slug(row["name"])
            new.append(lga)
        else:
            for k, v in fields.items():
                setattr(lga, k, v)
            lga.slug = _slug(row["name"])
            changed.append(lga)
        lgas[key] = lga
    LGA.objects.bulk_create(new, batch_size=500)
    LGA.objects.bulk_update(changed, ["name", "slug", "latitude", "longitude"], batch_size=500)
    say(f"LGAs: {len(data['lgas'])} ({len(new)} new)")

    if not include_wards:
        return
    lga_ids = {(l.state.code, l.code): l.pk for l in LGA.objects.select_related("state")}
    wards = {(w.lga_id, w.code): w for w in Ward.objects.all()}
    new, changed = [], []
    for row in data["wards"]:
        lga_id = lga_ids[(row["state"], row["lga"])]
        ward = wards.get((lga_id, row["code"]))
        if ward is None:
            new.append(Ward(lga_id=lga_id, code=row["code"], name=row["name"]))
        elif ward.name != row["name"]:
            ward.name = row["name"]
            changed.append(ward)
    Ward.objects.bulk_create(new, batch_size=1000)
    Ward.objects.bulk_update(changed, ["name"], batch_size=1000)
    say(f"Wards: {len(data['wards'])} ({len(new)} new)")


def _slug(name):
    from django.utils.text import slugify

    return slugify(name)
