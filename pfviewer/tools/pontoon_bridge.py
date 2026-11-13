"""pontoon_bridge.py — the floating bridge over the Assiniboine at Main Street below Upper Fort Garry (1870s).

    ~/.venvs/pfgis/bin/python tools/pontoon_bridge.py

Mike, 2026-11-05, from a c. 1874 photograph taken from the south bank (Upper Fort Garry, the HBC warehouse and the
steamer Dakota at the landing): "it looks like there was a pontoon bridge over the Assiniboine at Main in 1874". A
City of Winnipeg archives photo is catalogued as "Pontoon Bridge, Fort Garry and Warehouse from south side
Assiniboine River" (https://winnipeginfocus.winnipeg.ca/i00040, undated). No dates found: born 1874 (Mike's photo; it
may be older), died when the first Main Street bridge opened (1881, City chronology) — both guesses. The scow ferry
(CONFIG.ferries 'Assiniboine ferry') used to stop when the pontoon started; since Begg (ferries running 1876, 1879) it runs on to 1881.

Placed on the line of 'Main Street Bridge (1st)' (data/pastforward_2026_bridges.geojson), narrowed to DECK_W;
bridge_fit trims the ends to the banks, bridge_style 'pontoon' (index.html buildPontoonBridge). Written into the same
bridges file (its own feature replaced on a re-run)."""
import os, json, math, uuid
from shapely.geometry import Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG, NAME, DECK_W = 'tools/pontoon_bridge.py', 'Assiniboine pontoon bridge (Main Street)', 4.5
BORN, DIED = '1874-05-01', '1881-06-01'
C_LAT = 49.885; K = math.cos(math.radians(C_LAT)) * 111320; KY = 110574
m = lambda q: ((q[0] + 97.132) * K, (q[1] - C_LAT) * KY)
ll = lambda q: [round(q[0] / K - 97.132, 9), round(q[1] / KY + C_LAT, 9)]

path = os.path.join(DATA, 'pastforward_2026_bridges.geojson'); B = json.load(open(path))
B['features'] = [f for f in B['features'] if TAG not in f['properties'].get('source_file', '')]
f = next(f for f in B['features'] if f['properties']['name'] == 'Main Street Bridge (1st)')
c = list(Polygon([m(q) for q in f['geometry']['coordinates'][0]]).minimum_rotated_rectangle.exterior.coords)
e = max(((c[i], c[i + 1]) for i in range(4)), key=lambda q: math.dist(*q)); L = math.dist(*e)
ux, uz = (e[1][0] - e[0][0]) / L, (e[1][1] - e[0][1]) / L; nx, nz = -uz, ux
cx, cz = sum(p[0] for p in c[:4]) / 4, sum(p[1] for p in c[:4]) / 4
ring = [(cx + ux * a * L / 2 + nx * b * DECK_W / 2, cz + uz * a * L / 2 + nz * b * DECK_W / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
uid = str(uuid.uuid5(uuid.UUID('6a2e9f13-4c7b-4d21-9e85-0b3c7a1d5f42'), NAME))
props = {'id': uid, 'uid': uid, 'pf_uid': uid, 'name': NAME, 'type': 'bridge', 'material': 'wood', 'bridge_style': 'pontoon', 'floors': 1,
         'born': BORN, 'died': DIED, 'born_basis': 'guess: Mike\'s c. 1874 photo', 'died_basis': 'guess: replaced by the first Main Street bridge (1881)',
         'date_precision': {'born': 'year', 'died': 'year'}, 'bridge_fit': True, 'cohort': 'bridges',
         'source_file': TAG + ': Mike\'s photograph (2026-11-05); https://winnipeginfocus.winnipeg.ca/i00040',
         'notes': f'Floating plank deck on scows, {DECK_W} m wide, on the line of the 1881 bridge.'}
B['features'].append({'type': 'Feature', 'properties': props, 'geometry': {'type': 'Polygon', 'coordinates': [[ll(q) for q in ring]]}})
json.dump(B, open(path, 'w'), ensure_ascii=False)
print(NAME, f'{L:.0f} m before bank fit, {DECK_W} m wide, {BORN[:4]}–{DIED[:4]}')
