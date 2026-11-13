"""mill_street_stack.py — the Winnipeg Electric Railway Company's Mill Street plant: its 225-foot smokestack, and dates
for the Goad pieces of the plant.

    ~/.venvs/pfgis/bin/python tools/mill_street_stack.py

Mike, 2026-11-05: the 'Winnipeg Electric street railway powerhouse' (e1a2663a, Goad sheets 3/54/55) "should have a very
tall smokestack". MHS, https://mhs.mb.ca/docs/sites/millsubstation.shtml (41-55 Mill Street): the two-storey brick
substation was built in 1905 and went into service mid-1906; a two-storey steam plant (108 × 120 ft) was added at its
east end in 1911, its ten coal-fired boilers vented by a 225-foot smokestack, "long an identifying feature of 41 Mill
Street", demolished 1969-70; the steam plant went a few years later, then the substation; a ballpark is there now.

The stack: a 68.6 m brick shaft, STACK_BASE m across tapering to STACK_TOP (sizes a guess for a stack that tall), born
1911, died 1970, smoking. Placed just east of e1a2663a (the steam plant's end of the works; the plant itself postdates
Goad 1906 and isn't drawn — the spot is a guess). The Goad pieces of the plant (born procedurally 1880–1901) get born 1905
(MHS) and died 1975 (a PLACEHOLDER: "a few years" after the stack; the 1999 ballpark grandstand stands on them).
Writes the stack into data/pastforward_2026_additions.geojson and the dates into data/building_history.json."""
import os, json, math, uuid
from shapely.geometry import shape, Point
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG, MHS = 'tools/mill_street_stack.py', 'https://mhs.mb.ca/docs/sites/millsubstation.shtml'
HOUSE = 'e1a2663a-9a97-4a46-a40c-858a488ca926'
PLANT = ['642b66e8', 'e1a2663a', '7162ddbb', 'abbf639a', '954f9ad6']   # uid prefixes: the Winnipeg Electric Street Railway pieces on Mill St
STACK_M, STACK_BASE, STACK_TOP, FLOOR_H = 68.6, 6.4, 4.2, 4.2        # FLOOR_H: CONFIG.building.floorHeight
feats = {}
for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']:
    u = f['properties'].get('uid') or ''
    if u[:8] in PLANT and 'Electric' in (f['properties'].get('name') or ''): feats[u] = f
assert len(feats) == len(PLANT), feats.keys()
g = shape(feats[HOUSE]['geometry']); c = g.centroid
K = 111320 * math.cos(math.radians(c.y)); KY = 111320
east = max(q[0] for q in g.exterior.coords)
cx, cy = east + (STACK_BASE / 2 + 2.0) / K, c.y   # 2 m clear of the house's east end
ring = [[round(cx + STACK_BASE / 2 * math.cos(a) / K, 8), round(cy + STACK_BASE / 2 * math.sin(a) / KY, 8)]
        for a in (2 * math.pi * i / 16 for i in range(16))]; ring.append(ring[0])
uid = str(uuid.uuid5(uuid.UUID('3b8e1f62-5c0a-4d97-8e21-7a4f0c9d2b56'), 'mill street stack'))
props = {'uid': uid, 'pf_uid': uid, 'name': 'Winnipeg Electric Railway Co. smokestack (Mill Street)', 'material': 'brick',
         'floors': round(STACK_M / FLOOR_H, 2), 'roof_type': 'flat', 'no_windows': True, 'parapet': False, 'chimney': False,
         'taper_top': [STACK_TOP, STACK_TOP], 'smoke_stack': True, 'born': '1911-06-01', 'died': '1970-06-01',
         'born_basis': 'documented (MHS: 1911 steam plant)', 'died_basis': 'documented (MHS: demolished 1969-70)',
         'date_precision': {'born': 'year', 'died': 'year'}, 'cohort': 'manual', 'source_file': TAG, 'sources': [MHS],
         'footprint_source': f'guess: a {STACK_BASE} m round base just east of the Goad powerhouse ({HOUSE[:8]})',
         'notes': '225 ft (68.6 m) stack for the ten coal-fired boilers of the 1911 steam plant.'}
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); add = json.load(open(path))
add['features'] = [f for f in add['features'] if f['properties'].get('source_file') != TAG]
add['features'].append({'type': 'Feature', 'properties': props, 'geometry': {'type': 'Polygon', 'coordinates': [ring]}})
json.dump(add, open(path, 'w'), ensure_ascii=False)
hp = os.path.join(DATA, 'building_history.json'); H = json.load(open(hp))
for u, f in feats.items():
    e = H['buildings'].setdefault(u, {}); e['name'] = f['properties']['name']
    e['sources'] = sorted(set(e.get('sources', []) + [MHS, TAG]))
    e['notes'] = 'Mill Street substation: built 1905 (MHS); died PLACEHOLDER 1975 — demolished a few years after the 1969-70 stack; the ballpark (1999) is on the site.'
    e['set'] = {**e.get('set', {}), 'born': '1905-06-01', 'born_basis': 'documented', 'died': '1975-06-01', 'died_basis': 'placeholder',
                'date_precision': {'born': 'year', 'died': 'year'}}
json.dump(H, open(hp, 'w'), indent=1, ensure_ascii=False)
print(f'stack {STACK_M} m at {cx:.6f},{cy:.6f}; {len(feats)} plant pieces dated 1905–1975')
