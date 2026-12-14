#!/usr/bin/env python3
"""Industrial Bureau Exposition Building, 269 Main (opened 2 Mar 1912, demolished Mar–Apr 1935 for the Federal Building) —
Mike, batch 8 ("ex building": columns, domes at the NW and SW corners) + his 1920 skyline photo (~/sandbox/refs/WH-000035,
Main St frontage px 4343,989 → 4595,1068) + the 1912 postcard archive.org/details/PC000943 (long colonnaded front, ~2 tall storeys,
a rounded domed pavilion at each end, a raised centre entrance).

Placed on the old Manitoba Hotel / NPMR lot (MHS 'Nor'Wester / Manitoba Hotel'): the Main St front of today's 269 Main
(OSM way/33164477) extended to the Water St corner (N) and to Wesley Ave (S), ~96 m. Depth 24 m is a guess (the CNoR station
and offices stay behind it). The 1913 market and the later convention hall / art gallery additions are not drawn.
Writes (re-runnable): data/building_history.json (pieces under it die 1911), data/pastforward_2026_additions.geojson."""
import os, json, math, uuid
from shapely.geometry import shape, Polygon, mapping
from shapely import transform as T
from pyproj import Transformer
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/exposition_building_2026_11_17.py'
SRC = 'Mike issue report 2026-11-17 (R tool), batch 8 + 1920 skyline photo WH-000035'
MHS = 'https://mhs.mb.ca/docs/sites/norwester.shtml'
PC = 'https://archive.org/details/PC000943'
NS = uuid.UUID('e7a0b1c2-1117-4e0b-9b55-2026111709ee')
FW = Transformer.from_crs(4326, 32614, always_xy=True); BW = Transformer.from_crs(32614, 4326, always_xy=True)
to_m = lambda g: T(g, lambda a: np.column_stack(FW.transform(a[:, 0], a[:, 1])))
to_ll = lambda g: T(g, lambda a: np.round(np.column_stack(BW.transform(a[:, 0], a[:, 1])), 7))

A = {}
for fn in ('pastforward_2026_assessment.geojson', 'pastforward_2026_additions.geojson', 'pastforward_2026_osm.geojson',
           'pastforward_2026_mcphillips1910.geojson'):
    for f in json.load(open(os.path.join(DATA, fn)))['features']:
        p = f['properties']; k = p.get('uid') or p.get('pf_uid')
        if k and p.get('source_file') != TAG: A.setdefault(k, f)
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']

BORN, DIED = '1912-03-02', '1935-04-15'
why_dead = 'placeholder: under the Industrial Bureau Exposition Building (built 1911, opened 2 Mar 1912; MHS)'
def live(u): p = dict(A[u]['properties']); p.update(H.get(u, {}).get('set', {})); return p
def yr(s):
    try: return int(str(s)[:4])
    except (TypeError, ValueError): return None

# Main St front: the west wall of 269 Main (OSM way/33164477), bearing ~160°
for l in open(os.path.expanduser('~/gisdata/osm/wpg40_buildings.ndjson')):
    f = json.loads(l)
    if f['p'].get('id') == 'w33164477': vic = to_m(Polygon(f['g'][0][0])); break
cs = list(vic.exterior.coords)
a, b = max(((cs[i], cs[i + 1]) for i in range(len(cs) - 1)),
           key=lambda e: math.dist(*e) if 150 < math.degrees(math.atan2(e[1][0] - e[0][0], e[1][1] - e[0][1])) % 360 < 170 else 0)
L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (d[1], -d[0])   # n: into the lot (east)
if (n[0] * (vic.centroid.x - a[0]) + n[1] * (vic.centroid.y - a[1])) < 0: n = (-n[0], -n[1])
o = (a[0] - 4.5 * d[0], a[1] - 4.5 * d[1])   # NW corner of the lot (Water St), 4.5 m past the modern chamfer
P = lambda u, v: (o[0] + u * d[0] + v * n[0], o[1] + u * d[1] + v * n[1])
rect = lambda u0, u1, v0, v1: Polygon([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
circ = lambda u, v, r, k=16: Polygon([P(u + r * math.cos(2 * math.pi * i / k), v + r * math.sin(2 * math.pi * i / k)) for i in range(k)])
FRONT, DEPTH = 96, 24
face_bearing = (math.degrees(math.atan2(-n[0], -n[1]))) % 360   # the way the front looks (west-south-west)

feats = []
def piece(key, g, props, note):
    u = str(uuid.uuid5(NS, key))
    feats.append({'type': 'Feature', 'geometry': mapping(to_ll(g)), 'properties': {
        'name': 'Industrial Bureau Exposition Building', 'address': '269 Main Street', 'material': 'stone',
        'born': BORN, 'died': DIED, 'born_basis': f'opened 2 Mar 1912 ({MHS})',
        'died_basis': f'demolition began Mar 1935, cleared by April for the Federal Building ({MHS})',
        'wall_color': '#D9D2BF', **props, 'uid': u, 'pf_uid': u, 'source_file': TAG, 'cohort': 'manual',
        'sources': [SRC, MHS, PC], 'notes': note}})
    return feats[-1]['properties']

hall = rect(0, FRONT, 0, DEPTH)
piece('hall', hall, {'floors': 2, 'floor_height': 5.0, 'roof_type': 'flat',
      'portico': {'bearing': round(face_bearing, 1), 'columns': 22, 'diameter': 0.9, 'base': 0.6, 'span': [0.09, 0.91], 'out': 0.8, 'height': 7.6}},
      'Long colonnaded exhibition hall on Main St (postcard PC000943). Footprint depth a guess.')
for k, u in (('NW', 5.0), ('SW', FRONT - 5.0)):
    piece(f'pavilion {k}', circ(u, 4.5, 6.0), {'floors': 2.7, 'floor_height': 5.0, 'roof_type': 'dome', 'roof_height': 6.5, 'roof_color': '#B9B2A2'},
          f'{k} corner pavilion: rounded corner under a dome (Mike: domes at the NW and SW corners; postcard). Size a guess.')
piece('entrance', rect(FRONT / 2 - 6, FRONT / 2 + 6, -1.2, 4), {'floors': 2.3, 'floor_height': 5.0, 'roof_type': 'flat'},
      'Raised centre entrance bay (postcard). Size a guess.')

# whatever stood on the lot dies the year before (only pieces standing in 1911, mostly under the new footprint)
lot = hall.union(circ(5.0, 4.5, 6.0)).union(circ(FRONT - 5.0, 4.5, 6.0))
killed = []
for u, f in A.items():
    p = live(u)
    if p.get('type') == 'fence' or H.get(u, {}).get('remove'): continue
    b, dd = yr(p.get('born')), yr(p.get('died'))
    if not ((b is None or b <= 1911) and (dd is None or dd > 1911)): continue
    try: g = to_m(shape(f['geometry']))
    except Exception: continue
    if g.area < 1 or not g.intersects(lot): continue
    if g.intersection(lot).area >= 0.3 * g.area:
        e = H.setdefault(u, {}); s = e.setdefault('set', {})
        s['died'] = '1911-06-01'; s['died_basis'] = why_dead
        if why_dead not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + why_dead).strip()
        e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG]))
        killed.append((u[:8], p.get('name'), p.get('born'), p.get('died')))
    elif g.intersection(lot).area > 2:
        print('  partly under (left):', u[:8], p.get('name'), round(g.intersection(lot).area), 'of', round(g.area))
print('front bearing', round(face_bearing, 1), 'length', FRONT, '| killed:', *killed, sep='\n  ')

json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
print(len(feats), 'pieces')
