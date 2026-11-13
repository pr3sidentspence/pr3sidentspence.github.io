"""provencher_2003.py — the third Provencher Bridge (2003) and the Esplanade Riel footbridge beside it.

    ~/.venvs/pfgis/bin/python tools/provencher_2003.py

Mike, 2026-11-05: the Esplanade Riel's restaurant and pylon (the OSM landmark way/59986837, 50 Provencher Blvd) showed
from 1941 (the roll year), and its deck was never drawn. Wikipedia (https://en.wikipedia.org/wiki/Provencher_Bridge,
https://en.wikipedia.org/wiki/Esplanade_Riel): the 1918 bridge was dismantled in 2001; the new four-lane bridge was
built July 2001 – September 2003; the Esplanade Riel was completed in 2003 (officially opened summer 2004), "5 metres"
wide, on the line of the old Broadway Bridge. The landmark's year (2003) is in tools/building_years.json.

Spans, drawn straight between the ends of OSM lines (~/gisdata/osm/feat/wpg_more.json), bridge_fit trimming them to
the banks: the footbridge on the Esplanade Riel footway way/33066632, the road bridge as two one-way decks on
way/25637282 (westbound) and way/25637315 (eastbound). The 1918 'Provencher Bridge' gets died 2001. Written into
data/pastforward_2026_bridges.geojson (its own features replaced on a re-run). Lines © OpenStreetMap contributors (ODbL)."""
import os, json, math, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/provencher_2003.py'
WIKI = 'https://en.wikipedia.org/wiki/Provencher_Bridge'
C_LAT = 49.891; K = math.cos(math.radians(C_LAT)) * 111320; KY = 111320
m = lambda q: ((q[0] + 97.127) * K, (q[1] - C_LAT) * KY)
ll = lambda q: [round(q[0] / K - 97.127, 9), round(q[1] / KY + C_LAT, 9)]
W = {w['id']: w for k in ('roads', 'misc') for w in json.load(open(os.path.expanduser('~/gisdata/osm/feat/wpg_more.json')))[k]}

SPANS = [   # name, OSM line, deck width m, props
    ('Esplanade Riel', 'way/33066632', 5.0, {'material': 'concrete', 'bridge_style': 'girder', 'born': '2003-09-01', 'born_basis': 'documented (completed 2003, opened 2004)',
                                             'notes': 'Cable-stayed footbridge; the pylon and the restaurant at midspan are the landmark way/59986837.'}),
    ('Provencher Bridge (3rd), westbound', 'way/25637282', 11.0, {'material': 'concrete', 'bridge_style': 'girder', 'born': '2003-09-01', 'born_basis': 'documented (built 2001–2003)'}),
    ('Provencher Bridge (3rd), eastbound', 'way/25637315', 11.0, {'material': 'concrete', 'bridge_style': 'girder', 'born': '2003-09-01', 'born_basis': 'documented (built 2001–2003)'}),
]
path = os.path.join(DATA, 'pastforward_2026_bridges.geojson'); B = json.load(open(path))
B['features'] = [f for f in B['features'] if TAG not in f['properties'].get('source_file', '')]
old = next(f for f in B['features'] if f['properties']['name'] == 'Provencher Bridge')
old['properties'].update(died='2001-07-20', died_basis=f'documented: dismantled 2001 for the third bridge ({WIKI})')
NS = uuid.UUID('7e1b4c2a-9d35-4f08-b6a1-3c5e8d2f0a97')
for name, osm, wd, extra in SPANS:
    p = W[osm]['p']; a, b = m(p[0]), m(p[-1]); L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = -uy, ux
    ring = [(a[0] + nx * s * wd / 2, a[1] + ny * s * wd / 2) for s in (-1, 1)] + [(b[0] + nx * s * wd / 2, b[1] + ny * s * wd / 2) for s in (1, -1)]
    ring.append(ring[0])
    uid = str(uuid.uuid5(NS, name))
    props = {'id': uid, 'uid': uid, 'pf_uid': uid, 'name': name, 'type': 'bridge', 'floors': 1, 'cohort': 'bridges', 'bridge_fit': True,
             'date_precision': {'born': 'year'}, 'source_file': f'{TAG}: OSM {osm} (ODbL); {WIKI}', **extra}
    B['features'].append({'type': 'Feature', 'properties': props, 'geometry': {'type': 'Polygon', 'coordinates': [[ll(q) for q in ring]]}})
    print(f'{name}: {L:.0f} m × {wd} m')
json.dump(B, open(path, 'w'), ensure_ascii=False)
