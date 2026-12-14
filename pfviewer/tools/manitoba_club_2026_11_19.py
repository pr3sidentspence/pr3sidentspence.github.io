#!/usr/bin/env python3
"""Manitoba Club, 194 Broadway — Mike 2026-11-19 (aerial): "complicated roof with lots of dormers".
City heritage report (Broadway-194-long.pdf, Aug 2017): built 1904–05, 3½ storeys, ~29.9 × 25.3 m (BP 987/1904, S. Frank Peters);
the east wing omitted then and added 1913 (BP 1744/1913, J.D. Atchison, $47,500, matching the original); 1910 sun room, 1930 rear
"Ladies' Annex" and 2007 stair on the south side (not drawn). "Numerous windowed hipped gable dormers on the low-pitched roofs of the
central area and projecting ends"; the west slope's mostly eyebrow dormers (drawn as ordinary ones).
Drawn as an H in the Goad 1906 outline's frame: west projecting end + recessed centre block (both 1904; its front ~8.5 m flat
behind a parapet, the dormered hip set back — Mike's 2nd aerial, which looked like a front expansion but is inside the 1906 outline) and the 1913 east end
mirroring the west, each 3½ storeys with a hip roof and dormers on its open sides; the rear of the centre 3 storeys, flat (the lower
roofs behind the centre block in the aerial). Centre block depth and the east wing's length are read off the aerial (guesses).
Writes (re-runnable): data/building_history.json, data/pastforward_2026_additions.geojson (source_file = this tool)."""
import os, json, math, uuid
from shapely.geometry import shape, Polygon, mapping
from shapely import transform as T
from pyproj import Transformer
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
TAG = 'tools/manitoba_club_2026_11_19.py'
SRC = 'Mike 2026-11-19 (aerial of the roof)'
REP = 'https://wpgopendata.blob.core.windows.net/heritage-resources-reports/Broadway-194-long.pdf'
NS = uuid.UUID('3c1b9f20-1119-4d7e-8a55-2026111901cb')
FW = Transformer.from_crs(4326, 32614, always_xy=True); BW = Transformer.from_crs(32614, 4326, always_xy=True)
to_m = lambda g: T(g, lambda a: np.column_stack(FW.transform(a[:, 0], a[:, 1])))
to_ll = lambda g: T(g, lambda a: np.round(np.column_stack(BW.transform(a[:, 0], a[:, 1])), 7))

A = {f['properties']['uid']: f for f in json.load(open(os.path.join(DATA, 'pastforward_2026_assessment.geojson')))['features']
     if f['properties'].get('uid')}
def U(prefix):
    m = [u for u in A if u.startswith(prefix)]; assert len(m) == 1, prefix; return m[0]
hp = os.path.join(DATA, 'building_history.json'); HJ = json.load(open(hp)); H = HJ['buildings']

ou = U('38d2a8eb'); g = to_m(shape(A[ou]['geometry'])); cs = list(g.exterior.coords)[:-1]
bu, bv = math.radians(70), math.radians(340)   # u east along Broadway, v north
pu = lambda p: p[0] * math.sin(bu) + p[1] * math.cos(bu); pv = lambda p: p[0] * math.sin(bv) + p[1] * math.cos(bv)
u0 = min(pu(p) for p in cs); v0 = max(pv(p) for p in cs)   # NW corner of the west end's front
def P(u, v):
    U_, V_ = u0 + u, v0 + v
    return (U_ * math.sin(bu) + V_ * math.sin(bv), U_ * math.cos(bu) + V_ * math.cos(bv))
rect = lambda a, b, c, d: Polygon([P(a, c), P(b, c), P(b, d), P(a, d)])
# Goad outline in this frame: west end u 0–9.6 (front v 0, back −24.7); centre front v −1.3, east wall u 29.2; back steps −24.0/−21.2
W, CX, CF, CH0, CB = 9.6, 29.2, -1.3, -9.8, -20.0   # centre: flat front to CH0, dormered hip CH0–CB, flat rear (top-down aerial, ~14.5 px/m)

op = A[ou]['properties']; oset = {k: v for k, v in H.get(ou, {}).get('set', {}).items() if k != 'remove'}
base = {'name': 'Manitoba Club', 'address': '194 Broadway', 'material': 'brick', 'floor_height': 3.9, **oset,
        'roof_color': '#5E6366', 'sources': [SRC, REP]}
orig = {**base, 'born': op.get('born'), 'born_basis': op.get('born_basis'), 'died': None,
        'footprint_source': f'Goad 1906 piece {ou[:8]}, split ({TAG})'}
feats = []
def piece(key, geom, props, note):
    u = str(uuid.uuid5(NS, key))
    feats.append({'type': 'Feature', 'geometry': mapping(to_ll(geom)),
                  'properties': {**props, 'uid': u, 'pf_uid': u, 'source_file': TAG, 'cohort': 'manual', 'notes': note}})

hip = {'floors': 3.5, 'roof_type': 'hip'}
piece('west end', rect(0, W, 0, -24.7), {**orig, **hip, 'dormer_sides': {'west': 4, 'north': 1, 'south': 1}},
      '1904–05 west projecting end: hip roof, dormers (eyebrow ones on the west slope in reality).')
piece('centre front', rect(W, CX, CF, CH0), {**orig, 'floors': 3, 'roof_type': 'flat', 'parapet': True},
      '1904–05 front of the centre block: flat roof behind the parapet with the carved stone panels (report), the hip roof set back (aerial).')
piece('centre', rect(W, CX, CH0, CB), {**orig, **hip, 'dormer_sides': {'north': 5, 'south': 5}},
      '1904–05 centre block between the projecting ends: set back behind the flat front; hip roof, five dormers a side (aerial). Depths read off the aerial.')
back = Polygon([P(W, CB), P(CX, CB), P(CX, -21.2), P(17.4, -21.2), P(17.4, -24.0), P(W, -24.0)])
piece('rear', back, {**orig, 'floors': 3, 'roof_type': 'flat'}, '1904–05 rear of the centre: lower flat roofs behind the centre block (aerial).')
piece('east end', rect(CX, CX + W, 0, -28.0), {**base, **hip, 'born': '1913-10-01', 'construction_months': 7, 'died': None,
      'born_basis': f'east wing addition completed 1913, BP 1744/1913, J.D. Atchison, matching the original ({REP})',
      'dormer_sides': {'east': 4, 'north': 1, 'south': 1}},
      '1913 east wing (omitted from the 1904 plans), mirroring the west end; length from the OSM outline (way/33068156), scaled to Goad.')

e = H.setdefault(ou, {}); e['remove'] = True
note = f'Replaced by four pieces with hip roofs and dormers ({TAG}).'
if note not in (e.get('notes') or ''): e['notes'] = ((e.get('notes') or '') + ' ' + note).strip()
e['sources'] = sorted(set(e.get('sources', []) + [SRC, TAG]))
why = 'placeholder: under the 1913 east wing (BP 1744/1913)'
for k in ('d0e026a5', '443bd8a5'):
    e = H.setdefault(U(k), {}); s = e.setdefault('set', {}); s['died'] = '1912-06-01'; s['died_basis'] = why
    e['sources'] = sorted(set(e.get('sources', []) + [REP, TAG]))

json.dump(HJ, open(hp, 'w'), indent=1, ensure_ascii=False)
ap = os.path.join(DATA, 'pastforward_2026_additions.geojson'); AD = json.load(open(ap))
AD['features'] = [f for f in AD['features'] if f['properties'].get('source_file') != TAG] + feats
json.dump(AD, open(ap, 'w'), ensure_ascii=False)
og = g; print('orig area', round(og.area), 'pieces', [round(to_m(shape(f['geometry'])).area) for f in feats],
              'orig covered', round(sum(to_m(shape(f['geometry'])).intersection(og).area for f in feats[:4])))
