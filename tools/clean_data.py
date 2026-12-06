"""Build the clean Nigeria dataset (states, LGAs, wards) from INEC + nigeria-lga-data."""
import json, re, sys, collections
src, out = sys.argv[1], sys.argv[2]
st = json.load(open(f'{src}/nigeria-inec-geo/data/states.json'))
lg = json.load(open(f'{src}/nigeria-inec-geo/data/lgas.json'))
wd = json.load(open(f'{src}/nigeria-inec-geo/data/wards.json'))
alt = json.load(open(f'{src}/nigeria-lga-data/src/data/lgas.json'))
caps = {s['name']: s['capital'] for s in json.load(open(f'{src}/nigeria-state-lga-data/data/nigeria.json'))['states']}

ROMAN = re.compile(r'^(?=[IVXL]+$)M*(C[MD]|D?C{0,3})(X[CL]|L?X{0,3})(I[XV]|V?I{0,3})$')
SMALL = {'of', 'and', 'the'}
def clean(s):
    s = re.sub(r'\s*-\s*', '-', s.strip())          # "ANIOCHA - SOUTH" -> "ANIOCHA-SOUTH"
    s = re.sub(r'-(NORTH|SOUTH|EAST|WEST|CENTRAL)\b', r' \1', s)  # compass words become separate words
    s = re.sub(r'\s*/\s*', '/', s)
    s = re.sub(r'\s+', ' ', s)
    words = []
    for i, w in enumerate(s.split(' ')):
        if ROMAN.match(w) and w not in ('DI', 'LI', 'MI', 'CI', 'VI') or w in ('II', 'III', 'IV', 'VI', 'VII'):
            words.append(w)
        elif i and w.lower() in SMALL:
            words.append(w.lower())
        else:
            words.append(''.join(p[:1].upper() + p[1:].lower() for p in re.split(r'([-/(.])', w)))
    out = ' '.join(words).replace("'S ", "'s ")
    out = re.sub(r"'([a-z])'", lambda m: "'" + m.group(1).upper() + "'", out)  # Igbere 'A'
    return re.sub(r'\s*/\s*', '/', out)

norm = lambda s: re.sub(r'[^a-z]', '', s.lower())
STATE_NAMES = {'FCT': 'Federal Capital Territory'}
altmap = {}
for a in alt:
    altmap[(norm(a['state'] if a['state'] != 'FCT' else 'Federal Capital Territory'), norm(a['name']))] = a
zones = {}
for a in alt: zones[norm(a['state'])] = a['geopoliticalZone']
zones[norm('Federal Capital Territory')] = zones.get(norm('FCT'), 'North Central')
capmap = {norm(k): v for k, v in caps.items()}
capmap[norm('Federal Capital Territory')] = capmap.get(norm('Abuja'), 'Abuja')

states = []
for s in st:
    name = STATE_NAMES.get(s['name'], clean(s['name']))
    states.append({'code': s['code'], 'name': name, 'capital': capmap.get(norm(name)) or ('Abuja' if s['name'] == 'FCT' else ''),
                   'zone': zones.get(norm(name), zones.get(norm(s['name']), ''))})
sname = {s['code']: s['name'] for s in states}
matched = 0; lgas = []
for l in lg:
    a = altmap.get((norm(sname[l['state_code']]), norm(l['name'])))
    if a: matched += 1
    lgas.append({'state': l['state_code'], 'code': l['code'], 'name': clean(l['name']),
                 'lat': a['coordinates']['lat'] if a else None, 'lng': a['coordinates']['lng'] if a else None})
wards = [{'state': w['state_code'], 'lga': w['lga_code'], 'code': w['code'], 'name': clean(w['name'])} for w in wd]
assert len(states) == 37 and len(lgas) == 774 and len(wards) == 8809
json.dump({'source': 'INEC (cvr.inecnigeria.org/pu) via nigeria-inec-geo; coordinates/zones via nigeria-lga-data (MIT)',
           'states': states, 'lgas': lgas, 'wards': wards}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print('lga coord matches', matched, '/774'); print([s for s in states if not s['capital'] or not s['zone']])
print([l['name'] for l in lgas if l['state'] == '10'])
print(collections.Counter(w['name'] for w in wards).most_common(3)); print(wards[:3])
