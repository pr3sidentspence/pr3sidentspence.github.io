"""westminster_church.py — Westminster (Presbyterian, now United) Church, 745 Westminster Ave, as pieces instead of the one
2-storey OSM block (way/73320126) the heritage import gave it (Mike, 2026-10-26: "the NE and SE corners are square towers
with flat roofs with elaborate parapets ... a distinctive circular window on the east side. The SE tower is taller").

    ~/.venvs/pfgis/bin/python tools/westminster_church.py

Pieces, fitted by eye to the OSM outline (local metres east/north of LON0/LAT0): the sanctuary with a steep gable roof
running east–west and the round window in its east gable; low side bodies along its north and south walls; the west
wing (hall / Sunday school); a porch on the east front; the two corner towers, flat-roofed with battlements and corner
pinnacles (index.html buildBattlements / buildRoseWindow). All heights, the stone (Tyndall), the porch and the wing
split are GUESSES from the outline and Mike's description — replace from photos. The heritage record's props (born
1910-07-04, heritage_url …) are carried over. The OSM feature is dropped in data/building_history.json (remove: true);
the pieces keep its osm_id so the city-tile builder still leaves the OSM outline out. Written into
data/pastforward_2026_additions.geojson (its own features replaced on a re-run)."""
import os, json, math, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
LON0, LAT0 = -97.1620, 49.8820
K = 111320 * math.cos(math.radians(LAT0))
ll = lambda x, y: [round(LON0 + x / K, 7), round(LAT0 + y / 111320, 7)]
OSM_UID, TAG = '4dacf0d1-dd27-5f52-9bef-b33203836291', 'tools/westminster_church.py'
STONE, TOWER_PARAPET = 'tyndall', {'merlon': 0.75, 'gap': 0.5, 'h': 0.8, 'pinnacle': {'h': 2.6, 'w': 0.9}}
# (key, name, x0, y0, x1, y1, height m, extra props)
PIECES = [
    ('nave', 'Westminster Church (sanctuary)', 22.8, 10.0, 50.5, 25.8, 13.0,
     {'church': True, 'roof_height': 7.5, 'rose_window': {'bearing': 90, 'd': 5.0, 'y': 10.0}}),
    ('south', 'Westminster Church (south aisle)', 22.8, 6.6, 44.7, 10.0, 8.0, {'church': True, 'roof_height': 1.5}),
    ('north', 'Westminster Church (north aisle)', 23.0, 25.8, 45.9, 31.0, 8.0, {'church': True, 'roof_height': 1.5}),
    ('hall', 'Westminster Church (west wing)', -12.8, 9.6, 22.8, 31.4, 9.5, {'church': True, 'roof_height': 5.0}),
    ('porch', 'Westminster Church (east porch)', 50.5, 15.0, 53.3, 22.2, 5.0, {'church': False, 'roof_type': 'flat', 'no_windows': True}),
    ('se_tower', 'Westminster Church (south-east tower)', 44.7, 4.2, 50.5, 10.0, 30.0, {'church': False, 'roof_type': 'flat', 'parapet': TOWER_PARAPET}),
    ('ne_tower', 'Westminster Church (north-east tower)', 45.4, 25.8, 51.0, 31.6, 23.0, {'church': False, 'roof_type': 'flat', 'parapet': TOWER_PARAPET}),
]
src = next(f for f in json.load(open(os.path.join(DATA, 'pastforward_2026_osm.geojson')))['features'] if f['properties'].get('pf_uid') == OSM_UID)
base = {k: src['properties'][k] for k in ('address', 'born', 'born_low', 'born_high', 'born_basis', 'died_basis', 'heritage_name',
                                          'heritage_date', 'heritage_url', 'osm_id') if k in src['properties']}
NS = uuid.UUID('7c3e5a12-0d4b-4e8f-a9c1-52b6e0f3d871')
path = os.path.join(DATA, 'pastforward_2026_additions.geojson'); add = json.load(open(path))
add['features'] = [f for f in add['features'] if f['properties'].get('source_file') != TAG]
for key, name, x0, y0, x1, y1, h, extra in PIECES:
    uid = str(uuid.uuid5(NS, key))
    props = {'uid': uid, 'pf_uid': uid, 'name': name, 'material': 'stone', 'wall_color': STONE, 'floors': round(h / 4.2, 2), 'type': 'church',
             **base, 'cohort': 'manual', 'source_file': TAG,
             'footprint_source': "fitted by eye to OSM way/73320126 from Mike's description (2026-10-26); heights guessed",
             'area_m2': round((x1 - x0) * (y1 - y0), 1), **extra}
    ring = [ll(x0, y0), ll(x1, y0), ll(x1, y1), ll(x0, y1), ll(x0, y0)]
    add['features'].append({'type': 'Feature', 'properties': props, 'geometry': {'type': 'Polygon', 'coordinates': [ring]}})
    print(f'{name}: {x1 - x0:.1f} × {y1 - y0:.1f} m, {h} m')
json.dump(add, open(path, 'w'), ensure_ascii=False)
hp = os.path.join(DATA, 'building_history.json'); H = json.load(open(hp))
H['buildings'][OSM_UID] = {'remove': True, 'note': f'replaced by the pieces from {TAG} (Mike, 2026-10-26)'}
json.dump(H, open(hp, 'w'), ensure_ascii=False, indent=1)
