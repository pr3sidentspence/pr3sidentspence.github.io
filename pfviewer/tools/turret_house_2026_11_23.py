#!/usr/bin/env python3
"""210 Maryland St ("Two Ten Recovery", OSM way/965251522) — Mike 2026-11-22: "cool looking house with a 3 story turret/tower on
SE corner. Looks old." 2026-11-23: the tower is in the OSM outline (the round bump at the SE corner) but should be taller:
3 full floors + a conical roof.
Drawn as two pieces: the house (the OSM outline, 2.5 storeys, hip roof; carries osm_id so the city-tile builder skips it) and a round
tower over the SE bump (3 floors, conical roof). Born 1905 (GUESS: the neighbouring houses are 1900–1907); material and roof colour guesses.
Writes (re-runnable): data/pastforward_2026_additions.geojson (source_file = this tool)."""
import os, json, math, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/turret_house_2026_11_23.py'; OID = 'way/965251522'
SRC = 'Mike 2026-11-22/23 issue reports (210 Maryland St turret house)'
NS = uuid.UUID('3c1b9f20-1123-4d7e-8a55-2026112301cb')
ring = None
for l in open(os.path.expanduser('~/gisdata/osm/wpg40_buildings.ndjson')):
    f = json.loads(l)
    if f['p'].get('id') == 'w965251522': ring = f['g'][0][0]; break
lo0, la0 = ring[0]; MLON, MLAT = 71500, 111000   # local metres east/north of the outline's first (SW) vertex; fine at this scale
ll = lambda x, y: [round(lo0 + x / MLON, 7), round(la0 + y / MLAT, 7)]
CX, CY, A = 11.8, 0.5, 1.8   # the SE bump: centre and apothem read off the outline's vertices
T = A * math.tan(math.radians(22.5))
# Octagon with its SW corner squared off, so the faces that look out are exactly S, SE (45°) and E, one window column each (Mike, 2026-11-23);
# the N / NE / NW / W faces mostly sit in the house roof. Faces (CCW): S (V0→V1), SE (V1→V2), E (V2→V3), NE, N, NW, W (V6→V0).
tower = [ll(CX + dx, CY + dy) for dx, dy in ((-A, -A), (T, -A), (A, -T), (A, T), (T, A), (-T, A), (-A, T))]; tower.append(tower[0])
WALL = '#A0604A'   # one brick colour for the house and the tower, so they match (Mike, 2026-11-23)
base = {'address': '210 MARYLAND STREET', 'material': 'brick', 'wall_color': WALL, 'born': '1905-06-01', 'died': None, 'floor_height': 3.2,
        'born_basis': 'placeholder: neighbouring houses on Maryland / Knappen are 1900–1907', 'sources': [SRC],
        'source_file': TAG, 'cohort': 'manual', 'footprint_source': f'OSM {OID} ({TAG})'}
def feat(key, coords, props, note):
    u = str(uuid.uuid5(NS, key))
    return {'type': 'Feature', 'geometry': {'type': 'Polygon', 'coordinates': [coords]}, 'properties': {**base, **props, 'uid': u, 'pf_uid': u, 'notes': note}}
feats = [feat('house', [[round(a, 7), round(b, 7)] for a, b in ring], {'name': 'Two Ten Recovery', 'floors': 2.5, 'roof_type': 'hip', 'osm_id': OID},
              'The house: OSM outline, 2.5 storeys (guess).'),
         feat('tower', tower, {'name': 'Two Ten Recovery tower', 'floors': 3, 'roof_type': 'conical', 'roof_height': 4.5, 'chimney': False,
               'window_sides': {'south': {'columns': [0.5]}, 'east': {'columns': [0.5]}, 'north': {'floors': []}, 'west': {'floors': []}}},
              'Round SE corner tower: 3 full floors and a conical roof (Mike, 2026-11-23). Size and cone height are guesses; windows: one column each on the S, SE and E faces (Mike).')]
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
print(len(feats), 'pieces')
